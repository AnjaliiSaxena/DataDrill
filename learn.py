from playwright.sync_api import sync_playwright
import re,os
files={'sql-asm.js':'node_modules/sql.js/dist/sql-asm.js','skulpt.min.js':'node_modules/skulpt/dist/skulpt.min.js','skulpt-stdlib.js':'node_modules/skulpt/dist/skulpt-stdlib.js','xlsx.full.min.js':'node_modules/xlsx/dist/xlsx.full.min.js'}
open('preview.html','w').write('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}[hidden]{display:none!important}</style>'+open('dist/page.html').read())
def route(rt):
    n=rt.request.url.split('/')[-1]
    rt.fulfill(path=files[n],content_type='text/javascript') if n in files else rt.abort()
