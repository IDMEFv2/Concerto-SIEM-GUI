import pkg_resources

from prewikka.renderer import RendererNoDataException
from prewikka.utils import html
from prewikka import version

from .. import D3Renderer


class SankeyPlugin(D3Renderer):
    renderer_type = "sankey"

    plugin_name = "D3 : Sankey"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("D3 Sankey renderer type")
    plugin_htdocs = (("d3-sankey", pkg_resources.resource_filename(__name__, 'htdocs')),)

    def render(self, data, query=None, **kwargs):
        sankey_data = {
            'nodes': data["nodes"],
            'links': data["edges"],
            'options': {"column_titles": []}
        }
        sankey_data['options'].update(kwargs)

        if not sankey_data['links']:
            raise RendererNoDataException

        htm = """
<link rel="stylesheet" type="text/css" href="d3-sankey/css/sankey.css">

<div id="chart-%(cssid)s"></div>
""" % {"cssid": kwargs["cssid"]}

        script = """
$LAB.script("%(d3js)s", "d3-sankey/js/d3.sankey.js", "d3-sankey/js/sankey.js").wait(function() {
    Sankey("%(cssid)s", %(data)s);
    $("#%(cssid)s").attr("resizeable", true);
});""" % {"d3js": self._d3_js_filename, "cssid": kwargs["cssid"], "data": html.escapejs(sankey_data)}

        return {'html': htm, 'script': script}
