# -*- coding: utf-8 -*-
#
# Configuration file for the Sphinx documentation builder.
#
# This file does only contain a selection of the most common options. For a
# full list see the documentation:
# http://www.sphinx-doc.org/en/master/config

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.
#
# import os
# import sys
# sys.path.insert(0, os.path.abspath('.'))

import json
import os
import re
import sys
import time

_here = os.path.dirname(os.path.abspath(__file__))

rst_prolog = """
.. |security| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">security</i>
.. |guide| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">developer_guide</i>
.. |terminal| raw:: html

   <i class="material-icons" style="vertical-align: middle;">computer</i>
.. |1| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_1</i>
.. |2| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_2</i>
.. |3| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_3</i>
.. |4| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_4</i>
.. |5| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_5</i>
.. |6| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_6</i>
.. |7| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_7</i>
.. |8| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_8</i>
.. |9| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">counter_9</i>
.. |10%| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">clock_loader_10</i>
.. |20%| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">clock_loader_20</i>
.. |40%| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">clock_loader_40</i>
.. |60%| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">clock_loader_60</i>
.. |80%| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">clock_loader_80</i>
.. |90%| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">clock_loader_90</i>
.. |pre-packaged| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">deployed_code</i>
.. |step-by-step| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">checklist</i>
.. |step| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">done_all</i>
.. |learn| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">local_library</i>
.. |cli| raw:: html

   <i class="material-symbols-outlined" style="vertical-align: middle;">terminal</i>
"""
project = 'PVXS'
copyright = time.strftime('%Y Michael Davidsaver, George McIntyre, Osprey DCS LLC, and SLAC')
author = 'Michael Davidsaver and George McIntyre'

# The version is the one the sibling pvxs checkout declares.
def _pvxs_version():
    path = os.path.join(_here, '..', '..', 'pvxs', 'configure', 'CONFIG_PVXS_VERSION')
    try:
        with open(path) as f:
            text = f.read()
        parts = [re.search(r'^PVXS_%s_VERSION\s*=\s*(\d+)' % k, text, re.M).group(1)
                 for k in ('MAJOR', 'MINOR', 'MAINTENANCE')]
        return '.'.join(parts[:2]), '.'.join(parts)
    except (OSError, AttributeError):
        print('WARNING: cannot read the pvxs version from {}'.format(path), file=sys.stderr)
        return 'unknown', 'unknown'

version, release = _pvxs_version()


# -- General configuration ---------------------------------------------------

# If your documentation needs a minimal Sphinx version, state it here.
#
# needs_sphinx = '1.0'

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.githubpages',
    'breathe',
    'sphinx_reredirects',
]

# Pages that moved keep their old URLs as redirects: the former root-level pages
# listed in legacy-redirects.json, and every page under the retired release/ and
# dev/ prefixes.
with open(os.path.join(_here, 'legacy-redirects.json')) as _f:
    redirects = json.load(_f)

for _dir, _subdirs, _files in os.walk(_here):
    _subdirs[:] = [d for d in _subdirs if not d.startswith(('_', '.')) and d not in ('xml', 'diagram_specs')]
    for _name in _files:
        if _name.endswith('.rst'):
            _doc = os.path.relpath(os.path.join(_dir, _name[:-4]), _here).replace(os.sep, '/')
            for _old in ('release', 'dev'):
                redirects['{}/{}'.format(_old, _doc)] = '/{}.html'.format(_doc)
for _page in ('genindex', 'search'):
    for _old in ('release', 'dev'):
        redirects['{}/{}'.format(_old, _page)] = '/{}.html'.format(_page)

# The suffix(es) of source filenames.
# You can specify multiple suffix as a list of string:
#
# source_suffix = ['.rst', '.md']
source_suffix = '.rst'

# The master toctree document.
master_doc = 'index'

# The language for content autogenerated by Sphinx. Refer to documentation
# for a list of supported languages.
#
# This is also used if you do content translation via gettext catalogs.
# Usually you set "language" from the command line for these cases.
language = 'en'

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = ['_build', 'xml', 'diagram_specs', 'Thumbs.db', '.DS_Store']

default_role = "any"
primary_domain = "cpp"

# The name of the Pygments (syntax highlighting) style to use.
pygments_style = None


# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.
#
html_theme = 'furo'

# Theme options are theme-specific and customize the look and feel of a theme
# further.  For a list of options available for each theme, see the
# documentation.
#
# html_theme_options = {}

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ['_static']

html_css_files = [
    'https://fonts.googleapis.com/icon?family=Material+Icons',
    'https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined',
]
html_js_files = [
    'spva-search-fix.js',
]

html_favicon = 'favicon.png'


# -- Options for HTMLHelp output ---------------------------------------------

# Output file base name for HTML help builder.
htmlhelp_basename = 'PVXSdoc'


# -- Options for LaTeX output ------------------------------------------------

latex_elements = {
    # The paper size ('letterpaper' or 'a4paper').
    #
    # 'papersize': 'letterpaper',

    # The font size ('10pt', '11pt' or '12pt').
    #
    # 'pointsize': '10pt',

    # Additional stuff for the LaTeX preamble.
    #
    # 'preamble': '',

    # Latex figure (float) alignment
    #
    # 'figure_align': 'htbp',
}

# Grouping the document tree into LaTeX files. List of tuples
# (source start file, target name, title,
#  author, documentclass [howto, manual, or own class]).
latex_documents = [
    (master_doc, 'PVXS.tex', 'PVXS Documentation',
     'Michael Davidsaver', 'manual'),
]


# -- Options for manual page output ------------------------------------------

# One entry per manual page. List of tuples
# (source start file, name, description, authors, manual section).
man_pages = [
    (master_doc, 'pvxs', 'PVXS Documentation',
     [author], 1)
]


# -- Options for Texinfo output ----------------------------------------------

# Grouping the document tree into Texinfo files. List of tuples
# (source start file, target name, title, author,
#  dir menu entry, description, category)
texinfo_documents = [
    (master_doc, 'PVXS', 'PVXS Documentation',
     author, 'PVXS', 'One line description of project.',
     'Miscellaneous'),
]


# -- Options for Epub output -------------------------------------------------

# Bibliographic Dublin Core info.
epub_title = project

# The unique identifier of the text. This can be a ISBN number
# or the project homepage.
#
# epub_identifier = ''

# A unique identification for the text.
#
# epub_uid = ''

# A list of files that should not be packed into the epub file.
epub_exclude_files = ['search.html']


# -- Extension configuration -------------------------------------------------


breathe_default_project = "PVXS"

breathe_projects = {
    "PVXS": "xml/pvxs",
    "PVXS_CMS": "xml/pvxs-cms",
    "EPICS_BASE": "xml/epics-base",
}
