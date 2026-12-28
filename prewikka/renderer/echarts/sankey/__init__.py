""" ECharts sankey plugin """

from prewikka.renderer import RendererNoDataException

from prewikka import version

from .. import EChartsRenderer


class EChartsSankeyPlugin(EChartsRenderer):
    renderer_type = "sankey"

    plugin_name = "ECharts : Sankey"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Sankey renderer type")

    def render(self, data, query, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """
        link_mapping = {}

        chart_options = {
            "title": [],
            "tooltip": {
                "trigger": "item"
            },
            "series": [{
                "type": "sankey",
                "draggable": False,
                "focusNodeAdjacency": True,
                "label": {
                    "formatter": "{b}"
                },
                "data": [],
                "links": []
            }]
        }

        for node in data["nodes"]:
            chart_options["series"][0]["data"].append(node)

        for edge in data["edges"]:
            chart_options["series"][0]["links"].append(dict(edge, label="%s > %s : %d" % (
                data["nodes"][edge["source"]]["name"],
                data["nodes"][edge["target"]]["name"],
                edge["value"]
            )))

        if not chart_options["series"][0]["data"]:
            raise RendererNoDataException

        extra_script = """
            myChart.setOption({
                tooltip: {
                    formatter: function(item) {
                        return _.escape(item.dataType == "edge" ? item.data.label : item.name);
                    }
                }
            });
        """

        return self.generate_html(kwargs, chart_options, link_mapping, extra_script=extra_script)
