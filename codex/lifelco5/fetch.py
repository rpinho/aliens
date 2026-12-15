from get import *
# Restore only selected public files. No need for a historical signed URL.
Path('../data').mkdir(exist_ok=True)
rows=json.load(open('selected.json'))
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 fetched=list(pool.map(pull,rows))
assert fetched==json.load(open('files.json')), 'Missing or changed frames, inspect before continuing'
