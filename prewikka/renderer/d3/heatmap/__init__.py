import pkg_resources
from collections import defaultdict

from prewikka.renderer import RendererNoDataException
from prewikka.utils import html
from prewikka import version

from .. import D3Renderer


class HeatmapPlugin(D3Renderer):
    renderer_type = "heatmap"

    plugin_name = "D3 : Heatmap"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("D3 Heatmap renderer type")
    plugin_htdocs = (("d3-heatmap", pkg_resources.resource_filename(__name__, 'htdocs')),)

    def render(self, data, query=None, **kwargs):
        heatmap_data = defaultdict(dict)

        heatmap_data["options"].update(kwargs)

        count = None

        for count, (yval, xval), links in data:
            heatmap_data[yval][xval] = count

        if count is None:
            raise RendererNoDataException

        script = """
 $LAB.script("%(d3js)s", "d3-heatmap/js/heatmap.js").wait(function() {
        Heatmap("#%(cssid)s", %(data)s);
        $("#%(cssid)s").attr("resizeable", true);
 });
""" % {"d3js": self._d3_js_filename, "cssid": kwargs["cssid"], "data": html.escapejs(heatmap_data)}

        return {'script': script}
