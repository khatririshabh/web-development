"""Export an already fitted ExtraaLearn pipeline. No training rows are needed."""
from pathlib import Path
import json
import joblib

base = Path(__file__).resolve().parents[1]
backend = base / 'python' / 'backend'
pipe = joblib.load(backend / 'lead.joblib')
prep, forest = pipe['prep'], pipe['model']
schema = json.loads((backend / 'schema.json').read_text())
assert list(forest.classes_) == [0, 1]
assert list(pipe.feature_names_in_) == schema['columns']
columns = []
for kind, step, names in prep.transformers_:
    if kind == 'numeric':
        columns.extend([[f] for f in names])
    elif kind == 'categorical':
        columns.extend([[f, v] for f, values in zip(names, step.categories_) for v in values])
assert len(columns) == forest.n_features_in_
trees = []
for estimator in forest.estimators_:
    tr = estimator.tree_
    # Trees are in pre-order. The left child is the following node.
    nodes = []
    for i in range(tr.node_count):
        if tr.children_left[i] == -1:
            nodes.append(float(tr.value[i,0,1]))
        else:
            assert tr.children_left[i] == i + 1
            nodes.append([int(tr.feature[i]),float(tr.threshold[i]),int(tr.children_right[i])])
    trees.append(nodes)

def encode(obj):
    return json.dumps(obj, ensure_ascii=True, allow_nan=False, separators=(',',':'))

worker = (base/'worker'/'service.mjs').read_text()
for token, obj in [('__ENCODER__', columns), ('__SCHEMA__',schema),
                   ('__FOREST__',trees), ('__PAGE__',(base/'worker'/'form.html').read_text())]:
    assert worker.count(token) == 1
    worker = worker.replace(token, encode(obj))
(base/'worker'/'index.js').write_text(worker)
print(f"Encoded {len(columns)} columns and {len(trees)} trees.")
