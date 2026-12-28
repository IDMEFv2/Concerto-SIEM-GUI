from __future__ import absolute_import, division, print_function, unicode_literals

import base64
import sys
import tempfile

from prewikka import error, pluginmanager
from prewikka.renderer import RendererBackend
from prewikka.siteconfig import tmp_dir

from prewikka import version


class CairoRenderer(RendererBackend):
    renderer_backend = "cairo"

    def render(self, params):
        for name, value in (("height", 450), ("width", 800)):
            # Cairo does not support sizes in percent
            if name not in params or type(params[name]) is not int:
                params[name] = value

    def hex2rgb(self, color):
        r = int(color[0:2], 16)
        g = int(color[2:4], 16)
        b = int(color[4:6], 16)

        return (r / 255.0, g / 255.0, b / 255.0)

    def generate_html(self, callback):
        with tempfile.NamedTemporaryFile(prefix=b"chart-", suffix=b".png", dir=tmp_dir) as temp:
            callback(temp.name)
            with open(temp.name, "rb") as f:
                data = base64.b64encode(f.read())

            return {'html': '<img src="data:image/png;base64,%s"></img>' % data}


class CairoPlugin(pluginmanager.PluginPreload):
    plugin_name = "Cairo renderer"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Cairo renderer backend")
    plugin_htdocs = (("cairo", tmp_dir),)
