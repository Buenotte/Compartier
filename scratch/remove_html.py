with open('src/pexels_browser.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = -1
end_idx = -1
for i, line in enumerate(lines):
    if line.startswith('HTML = r\"\"\"<!DOCTYPE html>'):
        start_idx = i
    if '</script></body></html>\"\"\"' in line:
        end_idx = i

if start_idx != -1 and end_idx != -1:
    new_lines = lines[:start_idx] + lines[end_idx+1:]
    with open('src/pexels_browser.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print('HTML-Block erfolgreich entfernt!')
else:
    print('Konnte HTML-Block nicht finden:', start_idx, end_idx)
