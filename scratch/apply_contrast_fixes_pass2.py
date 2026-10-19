"""Second pass: the surface fix set a light background, but these rules already
declared a light text colour later in the same block, which wins. Correct the
existing text colour so the light surface carries readable dark type (spec 45-47).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import apply_contrast_fixes as apply

apply.apply_block('static/css/study.css', '.study-trigger-btn',
                  '    color: #E8F1FF;', '    color: #163A5F;')
apply.apply_block('static/css/study.css', '.study-step-item',
                  '    color: #cbd5e1;', '    color: #294765;')
print('study trigger/step text colours corrected')
