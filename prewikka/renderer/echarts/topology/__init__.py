# -*- coding: utf-8 -*-

"""ECharts topology plugin."""

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsTopologyPlugin(EChartsRenderer):
    """ECharts topology plugin."""

    renderer_type = "topology"

    plugin_name = "ECharts : Topology"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Topology renderer type")

    def render(self, data, query=None, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- Dict containing the data for this chart
                {
                    "nodes": [(name, label, category),]
                    "links": [(source, target, name),]
                }
        """

        rutils = RendererUtils(kwargs)
        chart_nodes = []
        chart_links = []
        chart_categories = []
        chart_legend = []

        chart_options = {
            "legend": {             # Add a legend on the left
                "orient": "vertical",
                "x": "left",
                "data": []
            },
            "series": [{
                "type": "graph",
                "layout": "force",
                "categories": [],
                "nodes": [],
                "links": [],
                "roam": "scale",  # Enable the zoom but not the move
                "draggable": True,
                "symbolSize": 40,
                "edgeSymbol": ["none", "arrow"],
                "force": {
                    "repulsion": 1000,
                    "edgeLength": 60
                },
                "label": {
                    "normal": {
                        "show": "true",
                        "formatter": "{c}",  # Display the value attribute
                        "textStyle": {"color": "#333"}
                    }
                },
                "lineStyle": {
                    "normal": {
                        "color": "#666"
                    }
                }
            }]
        }

        for name, label, category, position in data["nodes"]:
            if category not in chart_legend:
                chart_legend.append(category)
                chart_categories.append({
                    "name": category,
                    "itemStyle": {
                        "normal": {
                            "color": "#" + rutils.get_color(category),
                            "borderColor": "#666"
                        }
                    }
                })

            node = {
                "name": name,
                "value": label,
                "category": chart_legend.index(category)
            }

            if position:
                node["fixed"] = True
                node["x"], node["y"] = position

            chart_nodes.append(node)

        for source, target, value in data["links"]:
            chart_links.append({"source": source, "target": target, "value": value})

        if not chart_nodes:
            raise RendererNoDataException

        chart_options["series"][0]["nodes"] = chart_nodes
        chart_options["series"][0]["links"] = chart_links
        chart_options["series"][0]["categories"] = chart_categories
        chart_options["legend"]["data"] = chart_legend

        extra_script = """
            myChart.setOption({
                tooltip: {
                    formatter: function(item) {
                        return item.dataType == "edge" ? item.value : item.name;
                    }
                }
            });

            /*
             * Handle the node click event ourselves, as we don't want
             * a drag-and-drop event to trigger it.
             */
            myChart.on("mousedown", function(event) {
                myChart.clickPosition = [event.event.offsetX, event.event.offsetY];
            });

            myChart.on("mouseup", function(event) {
                if ( myChart.clickPosition[0] == event.event.offsetX && myChart.clickPosition[1] == event.event.offsetY )
                    dom.trigger("nodeclick", event);
            });

            /*
             * Overwrite this function because it gets called when dropping
             * a node and we want this node to remain fixed.
             */
            myChart.getModel().getSeriesByIndex(0).forceLayout.setUnfixed = function() {};

            /*
             * Emulate the ECharts2 getPosition() function.
             */
            dom.on("save_state", function(event) {
                var positions = [];
                myChart.getModel().getSeriesByIndex(0).getGraph().eachNode(function(node) {
                    var layout = node.getLayout();
                    if ( layout ) {
                        positions.push({
                            name: node.id,
                            position: [layout[0], layout[1]]
                        });
                    }
                });
                dom.trigger("saved_state", [positions]);
            });
        """

        return self.generate_html(kwargs, chart_options, extra_script=extra_script)
