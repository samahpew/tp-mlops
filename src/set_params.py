import re, sys

n_est, depth = sys.argv[1], sys.argv[2]
t = open('params.yaml', encoding='utf-8').read()
t = re.sub(r'n_estimators: \d+', f'n_estimators: {n_est}', t)
t = re.sub(r'max_depth: \d+', f'max_depth: {depth}', t)
open('params.yaml', 'w', encoding='utf-8', newline='\n').write(t)
print(f'params.yaml : n_estimators={n_est}, max_depth={depth}')
