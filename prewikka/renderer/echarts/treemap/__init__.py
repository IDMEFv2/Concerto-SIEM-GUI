""" ECharts treemap plugin """

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka.utils import html, json

from prewikka import version

from .. import EChartsRenderer


class EChartsTreemapPlugin(EChartsRenderer):
    renderer_type = "treemap"

    plugin_name = "ECharts : Treemap"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Treemap renderer type")

    def render(self, data, query, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """
        link_mapping = {}
        max_depth = len(kwargs["additional_paths"]) + 1
        rutils = RendererUtils(kwargs)

        chart_options = {
            "title": [],
            "tooltip": {
                "trigger": "item",
            },
            "series": [{
                "name": env.dataprovider.get_label(query[0].datatype),
                "type": "treemap",
                "leafDepth": 1,
                "left": 10,  # avoid too much space on the sides
                "right": 10,
                "data": [],
                "upperLabel": {
                    "normal": {
                        "show": True,
                        "height": 30
                    }
                },
                "levels": []
            }],
        }

        for i in range(max_depth):
            chart_options["series"][0]["levels"].append({
                "itemStyle": {
                    "normal": {
                        "borderColor": "#999" if i % 2 == 0 else "#777",
                        "borderWidth": 3,
                        "gapWidth": 1
                    }
                }
            })

        for count, series, link in data[0]:
            label = rutils.get_label(series)
            chart_options["series"][0]["data"].append({
                "id": label,
                "name": label,
                "value": count,
                "link": link
            })

        if not chart_options["series"][0]["data"]:
            raise RendererNoDataException

        extra_script = """
            var treemap = myChart._chartsMap[Object.keys(myChart._chartsMap)[0]];
            treemap._containerGroup.on("click", function(e) {
                var node = treemap.findTarget(e.offsetX, e.offsetY).node;
                var is_leaf = node.depth == %(max_depth)s;
                if ( node.children.length > 0 || ! is_leaf && ! "%(update_url)s" ) return;

                var path = [];
                while ( node ) {
                    path.unshift(node.name);
                    node = node.parentNode;
                }

                // Find the object in the chart options corresponding to the clicked node
                var pos = 1;
                var lastnode = null;
                var nodes = option.series[0].data;
                while ( nodes ) {
                    var found = null;
                    for ( var i = 0; i < nodes.length; i++ ) {
                        if ( nodes[i].name == path[pos] ) {
                            found = i;
                            break;
                        }
                    }
                    if ( found === null ) {
                        return;
                    }
                    else {
                        lastnode = nodes[found];
                        nodes = nodes[found].children;
                        pos += 1;
                    }
                }

                if ( is_leaf ) {
                    if ( lastnode.link ) $.ajax({url: lastnode.link});
                    return;
                }

                $.ajax({
                    url: "%(update_url)s",
                    method: "POST",
                    prewikka: {spinner: false},
                    data: $.extend({
                        current_path: path.slice(1),
                    }, %(options)s),
                    success: function(data) {
                        // Update the options with the new nodes
                        lastnode.children = data;
                        myChart.setOption({series: [{data: option.series[0].data}]});

                        // Zoom to the clicked node step by step, as it does not work otherwise
                        for ( var i = 1; i <= path.length; i++ ) {
                            myChart.dispatchAction({
                                type: "treemapRootToNode",
                                targetNodeId: path.slice(1, i).join(":")
                            });
                        }
                    }
                });
            });
        """ % {
            "max_depth": max_depth,
            "update_url": url_for("TreemapView.update", _default=None),
            "options": html.escapejs({
                "limit": query[0].limit,
                "selected_path": query[0].paths + kwargs["additional_paths"],
                "criteria": json.dumps(kwargs["base_criteria"])
            })
        }

        return self.generate_html(kwargs, chart_options, link_mapping, extra_script=extra_script)

    def update(self, data, **kwargs):
        rutils = RendererUtils(kwargs)
        curpath = env.request.parameters.getlist("current_path")
        ret = []
        for count, series, link in data:
            label = rutils.get_label(series)
            ret.append({
                "id": ":".join(curpath + [label]),
                "name": label,
                "value": count,
                "link": link
            })

        return ret
