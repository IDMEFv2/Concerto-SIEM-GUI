import pkg_resources
from prewikka import error, pluginmanager
from prewikka.renderer import RendererBackend

from prewikka import version


class D3Renderer(RendererBackend):
    renderer_backend = "d3"
    _d3_js_filename = "d3/js/d3.min.js"


class D3Plugin(pluginmanager.PluginBase):
    plugin_name = "D3 renderer"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("D3 renderer backend")
    plugin_htdocs = (("d3", pkg_resources.resource_filename(__name__, 'htdocs')),)
