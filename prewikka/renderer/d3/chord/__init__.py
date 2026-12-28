import pkg_resources
from collections import OrderedDict, defaultdict

from prewikka.renderer import RendererNoDataException
from prewikka.utils import html
from prewikka import version

from .. import D3Renderer


class ChordPlugin(D3Renderer):
    renderer_type = "chord"

    plugin_name = "D3 : Chord"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("D3 Chord renderer type")
    plugin_htdocs = (("d3-chord", pkg_resources.resource_filename(__name__, 'htdocs')),)

    def create_matrix(self, common_dict, rows):
        matrix_size = len(common_dict)
        matrix = [[0] * matrix_size for i in range(matrix_size)]

        for source, target, count in rows:
            matrix[common_dict[source]][common_dict[target]] += count
            if source != target:
                matrix[common_dict[target]][common_dict[source]] += count

        return matrix

    def render(self, data, query=None, **kwargs):
        common_index = 0
        common_dict = OrderedDict()
        rows = []
        links = defaultdict(dict)
        item = None

        for item in data:
            source, target = item.series
            source = html.escape(source or "n/a")
            target = html.escape(target or "n/a")

            links[source][target] = item.links

            if source not in common_dict:
                common_dict[source] = common_index
                common_index += 1

            if target not in common_dict:
                common_dict[target] = common_index
                common_index += 1

            rows.append((source, target, item.values))

        if item is None:
            raise RendererNoDataException

        chord_data = {
            'headers': [st for st in common_dict],
            'matrix': self.create_matrix(common_dict, rows),
            'links': links,
            'options': kwargs
        }

        chord_js = """
$LAB.script("%(d3js)s", "d3-chord/js/chord.js").wait(function() {
  Chord("%(cssid)s", %(data)s);
  $("#%(cssid)s").attr("resizeable", true);
});
""" % {"d3js": self._d3_js_filename, "cssid": kwargs["cssid"], "data": html.escapejs(chord_data)}

        # Max number of groups supported by chord diagram, before
        # drawing overlapsing elements
        # 360 degres, with a padding of 0.02 radians (by default)
        # Formula : 360 / ((kwargs.get('node_padding', 0.02) * 180) / math.pi)
        chord_limit = 314
        limit_exceeded = None
        if len(common_dict) > chord_limit:
            limit_exceeded = """
$("#limit-exceeded-continue").attr("id", "limit-exceeded-continue-%(cssid)s");
$("#limit-exceeded-abort").attr("id", "limit-exceeded-abort-%(cssid)s");

$("#limit-exceeded").modal({
    backdrop: 'static',
    keyboard: false
});

$("#limit-exceeded-continue-%(cssid)s").click(function() {
    %(chord_js)s
})

$("#limit-exceeded-abort-%(cssid)s").click(function() {
    $("#%(cssid)s").html("<p class=\\"renderer-elem-error\\">%(abortmsg)s</p>");
});
""" % {"chord_js": chord_js, "cssid": kwargs["cssid"], "abortmsg": _("Loading aborted by user")}

        htmlout = """
<link rel="stylesheet" type="text/css" href="d3-chord/css/chord.css">

<div id="chart-%(cssid)s"></div>

<div id="info-link-%(cssid)s">
  <div class="info-linkContainer">
    <div id="info-count-%(cssid)s"></div>
    <div id="info-target-link-%(cssid)s"></div>
    <div id="info-source-link-%(cssid)s"></div>
  </div>
</div>""" % {"cssid": kwargs["cssid"]}

        return {'html': htmlout, 'script': limit_exceeded if limit_exceeded else chord_js}
