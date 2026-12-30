# SPDX-License-Identifier: Apache-2.0
"""Regression: custom names survive actual iOS CSS and Android XML generation."""
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

import custominput
import gen
import mix
from theme_name import clean_name, android_resource_text, xml_comment_label

assert clean_name("Rock & Roll") == "Rock & Roll"
assert clean_name("A$&B") == "A$&B"
assert clean_name(" O'Brien / \\ :*? \"<>| ") == "OBrien"
assert clean_name("   ") == "내 테마"
assert len(clean_name("가" * 60)) == 40
assert android_resource_text("Rock & Roll") == "Rock &amp; Roll"
assert android_resource_text("@name") == r"\@name"
assert '--' not in xml_comment_label('a---b')
body = "### 배경\n\ncamp-dark-image\n\n### 말풍선\n\nbakery-light\n\n### 포인트색\n\n#123456\n\n### 테마 이름\n\nRock & Roll\n"
vals = custominput.resolve({'EVENT': 'issues', 'BODY': body})
assert vals['ACCENT'] == '#123456'
assert vals['NAME'] == 'Rock & Roll'
assert custominput.resolve({'EVENT': 'issues', 'BODY': body.replace('#123456', '_No response_')})['ACCENT'] == ''
cat = mix.catalog()
# One actual cross-platform source build (not just helper strings), including valid XML comments.
name = 'Rock & Roll $1 --- 한글 🌟'
theme = mix.mix(cat['camp-dark-image'], cat['bakery-light'], name=name, accent=vals['ACCENT'])
assert theme['accent'] == '#123456'
with tempfile.TemporaryDirectory(prefix='ktheme-name-') as tmp:
    root = Path(tmp)
    gen.gen_ios(theme, str(root / 'ios'))
    gen.gen_android(theme, str(root / 'android'), code=gen.version_code(theme))
    css = (root / 'ios' / 'KakaoTalkTheme.css').read_text(encoding='utf-8')
    assert "-kakaotalk-theme-name: '%s';" % name in css
    strings = ET.parse(root / 'android' / 'res' / 'values' / 'strings.xml')
    assert [el.text for el in strings.getroot()] == [name, name]
    ET.parse(root / 'android' / 'res' / 'values' / 'colors.xml')
print('커스텀 이름·포인트색 회귀 검사 통과')
