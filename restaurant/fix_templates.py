import re
import glob

template_dir = 'templates'
files = glob.glob(f'{template_dir}/**/*.html', recursive=True)

total_files = 0
for path in files:
    with open(path, 'r') as f:
        content = f.read()
    new_content = content

    # Fix: inside {% ... %} tags, add spaces around == and != when missing
    def fix_tag(m):
        inner = m.group(1)
        # add space around == (not preceded/followed by =, <, >)
        inner = re.sub(r'([^\s=!<>])==([^\s=])', r'\1 == \2', inner)
        inner = re.sub(r'([^\s=!<>])!=([^\s=])', r'\1 != \2', inner)
        return '{%' + inner + '%}'

    new_content = re.sub(r'\{%([^%]+)%\}', fix_tag, new_content)

    if new_content != content:
        print(f'FIXED: {path}')
        total_files += 1
        with open(path, 'w') as f:
            f.write(new_content)

print(f'--- {total_files} file(s) fixed ---')

# Now check menu_list.html specifically
menu_path = 'templates/produits/menu_list.html'
with open(menu_path, 'r') as f:
    lines = f.readlines()

print(f'\n--- menu_list.html (lines 25-50) ---')
for i, line in enumerate(lines[24:50], 25):
    print(f'{i}: {repr(line)}')
