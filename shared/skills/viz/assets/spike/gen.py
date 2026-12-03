import html
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent

TITLE = 'Background Jobs Spike'
TICKETS = 'https://example.com/browse/'
FIRST_OPTION = 'table'


def tip(text):
    return html.escape(text, quote=True)


def ticket(key):
    return '<a href="%s%s">%s</a>' % (TICKETS, key, key)


TERMS = {
    'job': ('job', 'One piece of work done after the request has answered, such as sending a receipt.'),
    'transaction': ('transaction', 'A group of database writes that all happen or all fail together.'),
    'outbox': ('outbox', 'A table the app writes in its own transaction. A separate process copies each row to the queue later.'),
}


def term(key, word=None):
    name, definition = TERMS[key]
    label = word or name
    return '<span class="chip def" data-tip="%s">%s</span>' % (tip('<b>%s</b><br>%s' % (name, definition)), label)


STATE_WORD = {
    'passed': 'confirmed',
    'partial': 'confirmed, with a limit',
    'failed': 'failed',
    'doc': 'documented',
}

EVIDENCE = [
    dict(n=1, state='passed', title='Jobs lost when the queue write fails', take='0 of 10,000',
         bars=[('Redis, second write', 37, '37 lost', 'was'), ('cloud queue, second write', 12, '12 lost', 'was'), ('jobs table, same transaction', 0, '0 lost', 'now')],
         text='Sample content. 10,000 orders were placed while the queue was made to refuse one write in 250. With a second write, the order was saved and its job was not. In one transaction, both were saved or neither was.'),
    dict(n=2, state='passed', title='Throughput of a jobs table', take='40× our peak',
         bars=[('jobs table, one worker', 1200, '1,200 / s', 'now'), ('our busiest hour', 30, '30 / s', 'was')],
         text='Sample content. One worker took jobs with <code>FOR UPDATE SKIP LOCKED</code> on the smallest database size we run. Our busiest hour last quarter was 30 jobs a second.'),
    dict(n=3, state='passed', title='A crashed worker', take='retried once',
         command='job 8841  taken    worker-a\nworker-a  killed\njob 8841  visible  after 30 s\njob 8841  done     worker-b',
         text='Sample content. The worker was killed halfway through a job. The job came back after its lock timed out and the next worker finished it. Nothing ran twice to completion.'),
    dict(n=4, state='partial', title='What a second service costs', take='1 more thing to run',
         text='Sample content. Redis would be the first service of its kind here: a new alarm set, a new backup and a new thing to upgrade. We counted the pieces from the vendor\'s setup guide. We did not run it in production.'),
    dict(n=5, state='doc', title='What the cloud queue promises', take='at least once',
         text='Sample content. The vendor documents delivery "at least once", so every job must be safe to run twice. That holds for the other two options as well.'),
]
PLANNED = [
    ('C1', 'A real crash', 'Kill a worker in staging mid-job and see the job finish once.'),
    ('C2', 'A real peak', 'Replay the busiest hour against staging and see no job wait over 5 s.'),
]

DECISIONS = [
    dict(n=1, name='Where jobs wait', on='new',
         pick='In a jobs table in the database the app already uses. The app adds the ' + term('job') + ' in the same ' + term('transaction') + ' as the order.',
         problem='An order must never be saved without its receipt job, and a job must never exist for an order that was rolled back.',
         down=[('Redis.', 'A second write that can fail on its own lost 37 jobs in 10,000 (E1), and it is one more service to run (E4).'),
               ('A cloud queue.', 'The same second write (E1). Closing the gap needs an outbox, which is a jobs table with extra steps.')],
         note='A jobs table tops out near 1,200 jobs a second on our smallest database (E2). Past that, this decision is revisited.',
         proof=[1, 2, 4], needs='SAMPLE-12 adds the table.'),
    dict(n=2, name='How a worker takes a job', on='new',
         pick='One row at a time with <code>FOR UPDATE SKIP LOCKED</code>, held under a 30 second lock that the worker renews while it runs.',
         problem='Two workers must never run the same job at once, and a crashed worker must not strand its job.',
         down=[('A status column and a sweeper.', 'Two steps where the lock is one, and a window in which two workers can both claim the row.')],
         proof=[3, 5], needs='SAMPLE-13 builds the worker.'),
    dict(n=3, name='When a job keeps failing', on='new',
         pick='Five tries with a doubling wait, then the row moves to a failed-jobs table and an alarm fires.',
         problem='A job that can never pass must not block the ones behind it or fail in silence.',
         down=[('Retry for ever.', 'The same error every minute, and nobody is told.')],
         proof=[3], needs='SAMPLE-13.'),
]

OPTIONS = [
    dict(key='table', name='Jobs table', take='1 write, 0 new services'),
    dict(key='redis', name='Redis', take='2 writes, 1 new service'),
    dict(key='cloud', name='Cloud queue', take='2 writes, 0 new services'),
]

GOOD, PARTLY, POOR = 'passed', 'partial', 'failed'
SCORE_WORD = {GOOD: 'good', PARTLY: 'partly', POOR: 'poor'}
CRITERIA = [
    ('No lost jobs', [(GOOD, 'The job is written in the order\'s transaction (E1).'),
                      (POOR, '37 lost in 10,000 when the second write failed (E1).'),
                      (POOR, '12 lost in 10,000 (E1). An outbox would close the gap.')]),
    ('Fast enough', [(GOOD, '1,200 jobs a second against a peak of 30 (E2).'),
                     (GOOD, 'Far above our peak.'),
                     (GOOD, 'Far above our peak.')]),
    ('Crash safe', [(GOOD, 'A killed worker\'s job was retried once (E3).'),
                    (PARTLY, 'Needs a second list and a sweeper that we would write.'),
                    (GOOD, 'Built in: an unfinished job becomes visible again (E5).')]),
    ('Nothing new to run', [(GOOD, 'The database is already there.'),
                            (POOR, 'A new service with its own alarms and backups (E4).'),
                            (PARTLY, 'Managed, but new access rules and a new bill.')]),
    ('Easy to inspect', [(GOOD, 'A select statement shows every waiting job.'),
                         (PARTLY, 'A separate client and no history.'),
                         (PARTLY, 'The vendor console, one message at a time.')]),
]

CHANGES = [
    dict(id='c1', key='new', label='new', short='Jobs table', points=3, owner='Platform team',
         title='Add the jobs and failed-jobs tables',
         delivers='The two tables from D1 and D3, with the index a worker needs.',
         what='One migration: <code>jobs</code> with kind, payload, run-after, tries and locked-until; <code>failed_jobs</code> with the same columns and the last error.',
         why='The order and its job are only safe together if they share a database (E1).',
         done=['An order and its job are saved in one transaction.', 'A rolled-back order leaves no job behind.']),
    dict(id='c2', key='SAMPLE-13', label='13', short='Worker', points=5, owner='Platform team',
         title='Background worker',
         delivers='The worker from D2 and D3.',
         what='Take one job at a time under a renewed lock, retry five times with a doubling wait, then move the row to failed jobs and raise the alarm.',
         why='The crash test only covered a killed process (E3). The planned checks cover staging.',
         done=['C1: a worker killed mid-job in staging leaves a job that finishes once.', 'C2: the replayed peak hour leaves no job waiting over 5 s.', 'A job that fails five times is in failed jobs and the alarm has fired.']),
]


def number(items, letter):
    for item in items:
        item['num'] = '%s%d' % (letter, item['n'])
        item['id'] = item['num'].lower()
    return {item['n']: item for item in items}


evidence_by_n = number(EVIDENCE, 'E')
number(DECISIONS, 'D')


def evidence_link(n):
    piece = evidence_by_n[n]
    return '<a href="#%s"><span class="dot %s"></span>%s %s</a>' % (piece['id'], piece['state'], piece['num'], piece['title'])


def decisions_resting_on(piece):
    return [decision for decision in DECISIONS if piece['n'] in decision['proof']]


def list_item(target, short_id, name):
    return ('<button type="button" class="ex-item" role="option" data-target="%s">'
            '<span class="ex-id">%s</span><span class="ex-name">%s</span></button>') % (target, short_id, name)


def explorer(items, panes, first, label):
    panes = panes.replace('class="ex-pane" id="%s"' % first, 'class="ex-pane active" id="%s"' % first, 1)
    items = items.replace('class="ex-item" role="option" data-target="%s"' % first,
                          'class="ex-item active" role="option" aria-selected="true" data-target="%s"' % first, 1)
    return ('<div class="explorer" data-explorer><div class="ex-body">'
            '<div class="ex-list" role="listbox" aria-label="%s">%s</div>'
            '<div class="ex-panes">%s</div></div></div>') % (label, items, panes)


def decision_pane(decision):
    turned_down = ''.join('<li><b>%s</b> %s</li>' % option for option in decision['down'])
    parts = [
        '<article class="ex-pane" id="%s">' % decision['id'],
        '<p class="kicker">%s · %s</p>' % (decision['num'], decision['on']),
        '<h3>%s</h3><p class="pick">%s</p>' % (decision['name'], decision['pick']),
        '<h4>Problem</h4><p>%s</p>' % decision['problem'],
        '<h4>Turned down</h4><ul>%s</ul>' % turned_down,
    ]
    if decision.get('note'):
        parts.append('<h4>Limit</h4><p>%s</p>' % decision['note'])
    parts.append('<h4>Proof</h4><p class="refs">%s</p>' % ''.join(evidence_link(n) for n in decision['proof']))
    parts.append('<h4>Needs</h4><p>%s</p></article>' % decision['needs'])
    return ''.join(parts)


def bar_row(label, value, text, kind):
    return ('<div class="row %s" data-tip="%s"><span class="label">%s</span>'
            '<i class="bar" data-value="%s"></i><b class="value">%s</b></div>') % (
                kind, tip('<b>%s</b><br>%s' % (label, text)), label, value, text)


def evidence_pane(piece):
    parts = [
        '<article class="ex-pane block ev" id="%s">' % piece['id'],
        '<p class="kicker">%s · <span class="state-word %s">%s</span></p>' % (piece['num'], piece['state'], STATE_WORD[piece['state']]),
        '<header><h3>%s</h3><p class="takeaway">%s</p></header>' % (piece['title'], piece['take']),
    ]
    if piece.get('bars'):
        parts.append('<div class="rows">%s</div>' % ''.join(bar_row(*bar) for bar in piece['bars']))
    if piece.get('command'):
        parts.append('<pre>%s</pre>' % html.escape(piece['command']))
    parts.append('<div class="ev-prose"><p>%s</p>' % piece['text'])
    resting = decisions_resting_on(piece)
    if resting:
        links = ''.join('<a href="#%s">%s %s</a>' % (d['id'], d['num'], d['name']) for d in resting)
        parts.append('<h4>Decisions that rest on it</h4><p class="refs">%s</p>' % links)
    parts.append('</div></article>')
    return ''.join(parts)


def evidence_grid():
    cells = []
    for piece in EVIDENCE:
        cell_tip = tip('<b>%s · %s</b><br>%s' % (piece['num'], piece['title'], STATE_WORD[piece['state']]))
        cells.append('<a class="evc" href="#%s" data-tip="%s"><span class="n"><span class="dot %s"></span>%s</span><b>%s</b></a>'
                     % (piece['id'], cell_tip, piece['state'], piece['num'], piece['take']))
    if PLANNED:
        planned_tip = tip('<br>'.join('<b>%s · %s</b><br>%s' % check for check in PLANNED))
        span = '%s–%s' % (PLANNED[0][0], PLANNED[-1][0])
        cells.append('<span class="evc plan" data-tip="%s"><span class="n">%s · planned</span><b>in staging</b></span>' % (planned_tip, span))
    return '<div class="evgrid">%s</div>' % ''.join(cells)


def evidence_stepper():
    options = ''.join('<option value="%s">%s · %s</option>' % (p['id'], p['num'], re.sub(r'<[^>]+>', '', p['title'])) for p in EVIDENCE)
    return ('<div class="explorer ev-one" data-ev><div class="dx-bar">'
            '<label class="ev-pick"><select aria-label="Pick a piece of evidence">%s</select></label>'
            '<span class="controls"><span class="dx-count"></span>'
            '<button type="button" data-ev-step="-1">← Previous</button>'
            '<button type="button" class="active" data-ev-step="1">Next →</button></span></div>'
            '<div class="ex-panes">%s</div></div>') % (options, ''.join(evidence_pane(p) for p in EVIDENCE))


def change_pane(change):
    if change['key'] == 'new':
        kicker = 'new ticket · draft, not yet created'
        headings = ('What', 'Why', 'Done when')
    else:
        kicker = '%s · existing ticket' % ticket(change['key'])
        headings = ('What changes', 'Why', 'Acceptance criteria to add')
    facts = ('<div class="facts"><div><b>%d</b><span>story points</span></div>'
             '<div><b class="who">%s</b><span>owner</span></div></div>') % (change['points'], change['owner'])
    done = ''.join('<li>%s</li>' % line for line in change['done'])
    return ''.join([
        '<article class="ex-pane" id="%s">' % change['id'],
        '<p class="kicker">%s</p><h3>%s</h3><p class="pick">%s</p>' % (kicker, change['title'], change['delivers']),
        facts,
        '<h4>%s</h4><p>%s</p>' % (headings[0], change['what']),
        '<h4>%s</h4><p>%s</p>' % (headings[1], change['why']),
        '<h4>%s</h4><ul class="ac">%s</ul></article>' % (headings[2], done),
    ])


def score_table():
    names = [option['name'] for option in OPTIONS]

    def pick_class(index):
        return 'pick' if OPTIONS[index]['key'] == FIRST_OPTION else ''

    head = ''.join('<th class="%s">%s</th>' % (pick_class(i), name) for i, name in enumerate(names))
    rows = []
    for criterion, cells in CRITERIA:
        tds = []
        for i, (state, why) in enumerate(cells):
            cell_tip = tip('<b>%s · %s</b><br>%s' % (names[i], criterion, why))
            tds.append('<td class="%s" data-tip="%s"><span class="dot %s"></span>%s</td>' % (pick_class(i), cell_tip, state, SCORE_WORD[state]))
        rows.append('<tr><th scope="row">%s</th>%s</tr>' % (criterion, ''.join(tds)))
    totals = [sum(1 for _, cells in CRITERIA if cells[i][0] == GOOD) for i in range(len(OPTIONS))]
    foot = ''.join('<td class="%s">%d of %d</td>' % (pick_class(i), total, len(CRITERIA)) for i, total in enumerate(totals))
    table = ('<div class="scroll scores"><table><thead><tr><th></th>%s</tr></thead><tbody>%s</tbody>'
             '<tfoot><tr><th scope="row">good</th>%s</tr></tfoot></table></div>') % (head, ''.join(rows), foot)
    return table, totals


WIDE = dict(width=712, height=168, two_lines=False, boxes={
    'app': (0, 20, 150, 40), 'queue': (240, 20, 200, 40), 'worker': (530, 20, 181, 40), 'store': (240, 108, 200, 40)})
PHONE = dict(width=358, height=216, two_lines=True, boxes={
    'app': (0, 8, 196, 48), 'queue': (0, 84, 196, 48), 'worker': (0, 160, 196, 48), 'store': (228, 122, 129, 48)})


def node(layout, key, kind, name, clause, tooltip):
    x, y, w, h = layout['boxes'][key]
    text_class = ' class="on-solid"' if kind == 'solid' else ''
    name_span = name if kind == 'solid' else '<tspan class="term">%s</tspan>' % name
    if layout['two_lines']:
        text = '<text%s x="%d" y="%d">%s</text><text%s x="%d" y="%d">%s</text>' % (
            text_class, x + 9, y + 20, name_span, text_class, x + 9, y + 37, clause)
    else:
        text = '<text%s x="%d" y="%d">%s · %s</text>' % (text_class, x + 10, y + 25, name_span, clause)
    box = '<rect class="node %s" x="%.1f" y="%.1f" width="%d" height="%d"/>' % (kind, x + .5, y + .5, w - 1, h)
    hit = '<rect class="hit" x="%d" y="%d" width="%d" height="%d"/>' % (x - 8, y - 8, w + 16, h + 16)
    return '<g class="part" data-tip="%s">%s%s%s</g>' % (tip('<b>%s</b><br>%s' % (name, tooltip)), hit, box, text)


def crisp(point):
    return (int(point[0]) + .5, int(point[1]) + .5)


def wire(points, kind=''):
    points = [crisp(point) for point in points]
    path = 'M%s %s' % points[0] + ''.join(' L%s %s' % point for point in points[1:])
    return '<path class="wire %s" d="%s"/>' % (kind, path)


def edge(layout, key, side):
    x, y, w, h = layout['boxes'][key]
    return {'left': (x, y + h / 2), 'right': (x + w, y + h / 2), 'top': (x + w / 2, y), 'bottom': (x + w / 2, y + h)}[side]


def main_wires(layout):
    if layout['two_lines']:
        return wire([edge(layout, 'app', 'bottom'), edge(layout, 'queue', 'top')]) + wire([edge(layout, 'queue', 'bottom'), edge(layout, 'worker', 'top')])
    return wire([edge(layout, 'app', 'right'), edge(layout, 'queue', 'left')]) + wire([edge(layout, 'queue', 'right'), edge(layout, 'worker', 'left')])


def worker_to_store(layout):
    if layout['two_lines']:
        start, end = edge(layout, 'worker', 'right'), edge(layout, 'store', 'bottom')
        return wire([start, (end[0], start[1]), end])
    start, end = edge(layout, 'worker', 'bottom'), edge(layout, 'store', 'right')
    return wire([start, (start[0], end[1]), end])


def queue_to_store(layout, kind):
    if layout['two_lines']:
        start, end = edge(layout, 'queue', 'right'), edge(layout, 'store', 'top')
        return wire([start, (end[0], start[1]), end], kind)
    return wire([edge(layout, 'queue', 'bottom'), edge(layout, 'store', 'top')], kind)


def second_write(layout):
    if layout['two_lines']:
        start, end = edge(layout, 'app', 'right'), edge(layout, 'store', 'top')
        return wire([start, (end[0] + 30, start[1]), (end[0] + 30, end[1])], 'bad')
    start, end = edge(layout, 'app', 'bottom'), edge(layout, 'store', 'left')
    label = '<text class="badtext" x="%d" y="%d">second write</text>' % (start[0] + 10, end[1] - 10)
    return wire([start, (start[0], end[1]), end], 'bad') + label


def flow_parts(layout, option):
    app = node(layout, 'app', 'cover', 'app', 'adds a job', 'Saves the order, then asks for its receipt job.')
    worker = node(layout, 'worker', 'cover', 'worker', 'runs it', 'Takes one job at a time and reports the result.')
    store = node(layout, 'store', 'waiting', 'Postgres', 'runs today', 'The database the app already uses. It holds the orders.')
    if option == 'table':
        queue = node(layout, 'queue', 'solid', 'jobs table', 'in Postgres', 'A table beside the orders. The order and its job are written in one transaction (E1).')
        return main_wires(layout) + queue_to_store(layout, '') + worker_to_store(layout) + app + queue + worker + store
    if option == 'redis':
        queue = node(layout, 'queue', 'cover', 'Redis list', 'new service', 'A new service to run, back up and upgrade (E4).')
    else:
        queue = node(layout, 'queue', 'cover', 'cloud queue', 'managed', 'The vendor runs it. Delivery is at least once (E5).')
    return main_wires(layout) + second_write(layout) + worker_to_store(layout) + app + queue + worker + store


def flow_svg(option, layout, variant):
    hatch = 'hatch-%s-%s' % (option['key'], variant)
    body = flow_parts(layout, option['key']).replace('class="node waiting"', 'class="node waiting" style="fill:url(#%s)"' % hatch)
    active = ' active' if option['key'] == FIRST_OPTION else ''
    pattern = ('<defs><pattern id="%s" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
               '<line x1="0.5" y1="0" x2="0.5" y2="7" stroke="var(--dim)"/></pattern></defs>') % hatch
    return '<svg class="flow pick-flow %s%s" data-flow="%s" viewBox="0 0 %d %d" role="img" aria-label="%s">%s%s</svg>' % (
        variant, active, option['key'], layout['width'], layout['height'], tip(option['name']), pattern, body)


def flow_picker():
    buttons = ''.join('<button type="button" class="%s" data-flow="%s" data-take="%s">%s</button>' % (
        'active' if option['key'] == FIRST_OPTION else '', option['key'], tip(option['take']), option['name']) for option in OPTIONS)
    drawings = ''.join(flow_svg(option, WIDE, 'wide') + flow_svg(option, PHONE, 'phone') for option in OPTIONS)
    return '<div class="controls above" data-flows>%s</div><div class="flows">%s</div>' % (buttons, drawings)


scores_html, totals = score_table()
first_take = next(option['take'] for option in OPTIONS if option['key'] == FIRST_OPTION)
first_name = next(option['name'] for option in OPTIONS if option['key'] == FIRST_OPTION)
first_total = totals[[option['key'] for option in OPTIONS].index(FIRST_OPTION)]
decisions_html = explorer(''.join(list_item(d['id'], d['num'], d['name']) for d in DECISIONS),
                          ''.join(decision_pane(d) for d in DECISIONS), DECISIONS[0]['id'], 'Decisions')
changes_html = explorer(''.join(list_item(c['id'], c['label'], c['short']) for c in CHANGES),
                        ''.join(change_pane(c) for c in CHANGES), CHANGES[0]['id'], 'Changes')
new_tickets = sum(1 for change in CHANGES if change['key'] == 'new')

body = f'''<div class="shell">
<nav class="toc" aria-label="Sections">
  <div class="mode controls"><button type="button" class="active" data-mode="explore">Explore</button><button type="button" data-mode="all">Read all</button></div>
  <a href="#top">What this is</a>
  <a href="#flow">How a job runs</a>
  <a href="#scores">Scores</a>
  <a href="#decisions">Decisions</a>
  <a href="#proof">Proof</a>
  <a href="#next">Changes</a>
</nav>
<main class="viz">
  <section class="prose" id="top">
    <p class="meta">{ticket('SAMPLE-11')} spike · sample content, replace all of it</p>
    <h1>How the app runs background jobs</h1>
    <p class="lead">Receipts are sent inside the checkout request today, so a slow mail server slows every order. This spike settles where a {term('job')} waits and who runs it: a jobs table in the database we already have. Read the decisions and say which you disagree with.</p>
    <p class="tally"><span><b>{len(DECISIONS)}</b> decisions, {DECISIONS[0]['num']}–{DECISIONS[-1]['num']}</span> <span><b>{len(EVIDENCE)}</b> pieces of evidence, {EVIDENCE[0]['num']}–{EVIDENCE[-1]['num']}</span></p>
  </section>

  <section class="block" id="flow">
    <p class="kicker">the three options</p>
    <header><h2>How a job runs</h2><p class="takeaway" data-flow-take>{first_take}</p></header>
    <p class="blead">Solid is what we recommend, hatched runs today, red is a write that can fail on its own. Hover any part.</p>
    {flow_picker()}
  </section>

  <section class="block" id="scores">
    <p class="kicker">comparison</p>
    <header><h2>Scores</h2><p class="takeaway">{first_name.lower()} {first_total} of {len(CRITERIA)}</p></header>
    <p class="blead">Each option against what we need. Hover a cell for the reason and its proof.</p>
    {scores_html}
  </section>

  <section class="prose" id="decisions">
    <p class="kicker">decisions</p>
    <header><h2>Decisions</h2><p class="takeaway">{len(DECISIONS)} decisions</p></header>
    {decisions_html}
  </section>

  <section class="prose" id="proof">
    <p class="kicker">proof</p>
    <header><h2>Proof</h2><p class="takeaway">{len(EVIDENCE)} checks, {len(PLANNED)} planned</p></header>
    <p>Green is confirmed, amber has a limit, outlined is documented by the vendor. Every run used a throwaway database. The planned checks run in staging.</p>
    {evidence_grid()}
    {evidence_stepper()}
  </section>

  <section class="prose" id="next">
    <p class="kicker">outcome</p>
    <header><h2>Changes</h2><p class="takeaway">{new_tickets} new ticket, {len(CHANGES) - new_tickets} update</p></header>
    <p>In order: the table first, since the worker reads it.</p>
    {changes_html}
  </section>
</main>
</div>
<div class="tip" id="tip" role="tooltip" hidden></div>'''

head = '<title>%s</title>\n<style>%s</style>\n' % (TITLE, (HERE / 'page.css').read_text())
script = '\n<script>%s</script>\n' % (HERE / 'page.js').read_text()
fonts = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400..700&display=swap">\n'
standalone = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
              '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
              + head + '</head>\n<body>\n' + body + script + '</body>\n</html>\n')
artifact = '<meta name="claude:viewport-fit-sides" content="cover">\n' + fonts + head + body + script
(HERE / 'spike.html').write_text(standalone)
(HERE / 'artifact.html').write_text(artifact)

ids = re.findall(r'\sid="([^"]+)"', body)
duplicates = sorted({i for i in ids if ids.count(i) > 1})
dead_links = sorted(set(re.findall(r'href="#([^"]+)"', body)) - set(ids))
visible = re.sub(r'<article class="ex-pane.*?</article>', ' ', body, flags=re.S)
visible = re.sub(r'<svg.*?</svg>', ' ', visible, flags=re.S)
visible = re.sub(r'data-tip="[^"]*"', '', visible)
visible = re.sub(r'<option.*?</option>', ' ', visible, flags=re.S)
words = len(re.sub(r'<[^>]+>', ' ', visible).split())
print('bytes', len(standalone), '| duplicate ids', duplicates, '| dead links', dead_links, '| words outside panes', words)
