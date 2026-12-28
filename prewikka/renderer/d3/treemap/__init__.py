import pkg_resources

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka.utils import html, json
from prewikka import version

from .. import D3Renderer


class TreemapPlugin(D3Renderer):
    renderer_type = "treemap"

    plugin_name = "D3 : Treemap"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("D3 Treemap renderer type")
    plugin_htdocs = (("d3-treemap", pkg_resources.resource_filename(__name__, 'htdocs')),)

    def _get_data(self, data, **kwargs):
        rutils = RendererUtils(kwargs)
        children = []

        for count, series, link in data[0]:
            label = rutils.get_label(series)
            children.append({'name': label, 'children': [{'name': label, 'value': count}], 'link': link})

        return {
            "name": "Treemap",
            "children": children,
            "options": kwargs
        }

    def update(self, data, **kwargs):
        return self._get_data([data], **kwargs)["children"]

    def render(self, data, query=None, **kwargs):
        data = self._get_data(data, **kwargs)

        if not data["children"]:
            raise RendererNoDataException

        htm = """
<link rel="stylesheet" type="text/css" href="d3-treemap/css/treemap.css">

<div id="chart-%(cssid)s"></div>
""" % {"cssid": kwargs["cssid"]}

        script = """
$LAB.script("%(d3js)s", "d3-treemap/js/treemap.js").wait(function() {
    Treemap("%(cssid)s", %(data)s, "%(updatelink)s", %(options)s);
    $("#%(cssid)s").attr("resizeable", true);
 });
        """ % {
            "d3js": self._d3_js_filename,
            "cssid": kwargs["cssid"],
            "data": html.escapejs(data),
            "updatelink": url_for("TreemapView.update", _default=None),
            "options": html.escapejs({
                "limit": query[0].limit,
                "selected_path": query[0].paths + kwargs["additional_paths"],
                "criteria": json.dumps(kwargs["base_criteria"])
            })
        }

        return {'html': htm, 'script': script}
