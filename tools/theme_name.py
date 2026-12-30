# SPDX-License-Identifier: Apache-2.0
"""One name policy for custom generation and the public issue form."""
import re
from xml.sax.saxutils import escape

NAME_MAX = 40
BAD_NAME = re.compile(r"""[\\/:*?"<>|'\x00-\x1f]""")


def clean_name(value):
    """Keep the display name filename- and single-quoted CSS-safe."""
    value = BAD_NAME.sub('', value or '')
    return ' '.join(value.split())[:NAME_MAX].strip() or '내 테마'


def android_resource_text(value):
    """Escape Android string literals separately from their enclosing XML."""
    value = value.replace('\\', '\\\\').replace("'", "\\'").replace('"', '\\"')
    if value.startswith(('@', '?')):
        value = '\\' + value
    return escape(value)


def xml_comment_label(value):
    # XML comments cannot contain --, including overlapping runs of hyphens.
    return re.sub(r'-{2,}', lambda m: ' '.join(m.group()), value)
