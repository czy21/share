import argparse
import json
import pathlib

parser = argparse.ArgumentParser()
parser.add_argument('-o', '--origin')
parser.add_argument('-t', '--target', nargs="+", default=[])
args: argparse.Namespace = parser.parse_args()

targets = []
archs = []

targets_file = pathlib.Path(__file__).joinpath("../../../../.targets.json").resolve()
targets_json = json.loads(targets_file.read_text()) if targets_file.exists() else {}

targets.extend([{'target': t, 'origin': 'remote'} for t in targets_json.keys()])
archs.extend(list(set(targets_json.values())))

config_path = pathlib.Path(__file__).joinpath("../../../../config").resolve()
global_profiles = config_path.joinpath("profiles.json")
for t in filter(lambda t: t != global_profiles, config_path.rglob("**/*profiles.json")):
    t = json.loads(t.read_text())
    target = t['target']
    targets.append({'target': target, 'origin': 'config'})

target_path = pathlib.Path(__file__).joinpath("../../../../target/linux").resolve()
for t in set([t.parent.relative_to(target_path).as_posix() for t in target_path.rglob("**/*.device.patch")]):
    target = t
    targets.append({'target': target, 'origin': 'target'})

if not args.origin:
    targets = list(filter(lambda t: t['origin'] in ['config', 'target'], targets))
else:
    targets = list(filter(lambda t: t['origin'] == args.origin, targets))

if args.target:
    targets = list(filter(lambda t: t['target'] in args.target, targets))

for t in sorted(targets,key=lambda t: t['target']):
    target, subtarget = t['target'].split("/", 1)
    t['target'] = target
    t['subtarget'] = subtarget

print("targets={0}".format(json.dumps(targets)))
print("archs={0}".format(json.dumps(archs)))