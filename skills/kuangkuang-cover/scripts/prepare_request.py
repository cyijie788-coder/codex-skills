#!/usr/bin/env python3
"""Prepare arguments for the built-in image generator; does not call an API."""
import argparse
import json
from pathlib import Path
from string import Template


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--person',required=True,type=Path)
    parser.add_argument('--title',required=True)
    parser.add_argument('--subtitle',required=True)
    parser.add_argument('--label',default='升学规划')
    parser.add_argument('--vertical',default='SHENG XUE')
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    person=args.person.expanduser().resolve()
    if not person.is_file(): parser.error('Person image does not exist.')
    for field in ['title','subtitle','label','vertical']:
        value=getattr(args,field)
        if not value.strip() or '\n' in value or '\r' in value:
            parser.error(field+' must be non-empty and on one line.')
    if len(args.title)>6: print('Note: title exceeds the measured short-title layout; review before generation.')
    prompt=Template((root/'references/prompt-template.txt').read_text()).substitute(
        title=args.title,subtitle=args.subtitle,label=args.label,vertical=args.vertical)
    output=args.output.expanduser().resolve()
    if output.exists(): parser.error('Output exists; choose a new filename to preserve previous requests.')
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({'referenced_image_paths':[str(person),str(root/'references/covers/state-enterprises.jpg')],
        'transparent_background':False,'prompt':prompt},ensure_ascii=False,indent=2)+'\n')
    print(output)


if __name__=='__main__': main()
