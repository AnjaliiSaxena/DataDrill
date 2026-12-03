import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('dist/site',exist_ok=True)
r=lambda f:open('src/'+f).read()
def head(extra=''):
    return '''<title>DataDrill</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap">
<style>
'''+r('app.css')+extra+'</style>\n'
tag=lambda u:f'<script src="https://{u}"></script>\n'
libs=''.join(map(tag,['cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/sql-asm.js','cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js','cdn.jsdelivr.net/npm/skulpt@1.2.0/dist/skulpt.min.js','cdn.jsdelivr.net/npm/skulpt@1.2.0/dist/skulpt-stdlib.js']))
main='const OUTPUTS='+open('outputs.json').read().replace('</','<\\/')+';\n'+'\n'.join(r(f) for f in ['data.js','questions.js','generator.js','bank.js','analysis.js','engines.js','learning.js','lessons_d1.js','lessons_d2.js','lessons_d3.js','lessons_t1.js','lessons_t2.js','lessons_t3.js','lessons_t4.js','streak.js','app.js'])
# page.html: the practice page on its own (no accounts)
open('dist/page.html','w').write(head()+r('body.html')+libs+'<script>\n'+main+'</script>\n')
# site/index.html: the full website with login and rooms
site=(head(r('account.css'))+'</head>\n<body>\n'+r('body.html')+libs+tag('cdn.jsdelivr.net/npm/@supabase/supabase-js@2.117.3/dist/umd/supabase.js')
      +'<script src="config.js"></script>\n<script>window.DD_ACCOUNTS=true;</script>\n<script>\n'+main+'</script>\n<script>\n'+r('avatars.js')+r('account.js')+'</script>\n')
open('dist/site/index.html','w').write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="color-scheme" content="light">\n<style>html,body{height:auto}body{margin:0}[hidden]{display:none!important}</style>\n'+site+'</body>\n</html>\n')
