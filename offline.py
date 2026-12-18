import json
from pathlib import Path
from main import state, execute
execute(2, True)
state.update(mode="replay", status="Автономный разбор · два фиксированных ответа без модели", model="")
html = Path('index.html').read_text(encoding='utf8').split('/* BOOT */')[0]
html += "state="+json.dumps(state,ensure_ascii=False)+";render();$('actions').style.display='none';</script></html>"
Path('offline-example.html').write_text(html,encoding='utf8')
