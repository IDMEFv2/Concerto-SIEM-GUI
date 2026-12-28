import pkg_resources

from prewikka import error, pluginmanager
from prewikka.renderer import RendererBackend

from prewikka import version


class RaphaelRenderer(RendererBackend):
    renderer_backend = "raphael"
    _raphael_js_filename = "raphael/js/raphael-min.js"


class RaphaelPlugin(pluginmanager.PluginPreload):
    plugin_name = "Raphael renderer"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Raphael.js renderer backend")
    plugin_htdocs = (("raphael", pkg_resources.resource_filename(__name__, 'htdocs')),)
