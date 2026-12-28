""" ECharts heatmap plugin """

from prewikka import version

from .. import EChartsRenderer


class EChartsHeatmapPlugin(EChartsRenderer):
    renderer_type = "heatmap"

    plugin_name = "ECharts : Heatmap"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Heatmap renderer type")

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
                "position": "top"
            },
            "grid": {
                "right": 100,
                "bottom": 50
            },
            "xAxis": [{
                "data": kwargs["xlegend"],
                "nameTextStyle": {
                    "fontSize": 14,
                    "fontWeight": "bold"
                }
            }],
            "yAxis": [{
                "type": "category",
                "data": kwargs["ylegend"],
                "inverse": True,
                "nameLocation": "start",
                "nameTextStyle": {
                    "fontSize": 14,
                    "fontWeight": "bold"
                },
                "splitArea": {
                    "show": True
                }
            }],
            "visualMap": {
                "inRange": {
                    "color": ["green", "gold", "red"]
                },
                "calculable": True,
                "orient": "horizontal",
                "left": "center",
            },
            "series": [{
                "name": env.dataprovider.get_label(query[0].datatype),
                "type": "heatmap",
                "data": [],
                "label": {
                    "normal": {
                        "show": True,
                        "color": "white",
                    }
                },
                "itemStyle": {
                    "emphasis": {
                        "shadowBlur": 10,
                        "shadowColor": "rgba(0, 0, 0, 0.5)"
                    }
                }
            }]
        }

        bounds = [None, None]
        for count, (yval, xval), links in data:
            chart_options["series"][0]["data"].append([xval, yval, count])
            if bounds[0] is None or count < bounds[0]:
                bounds[0] = count
            if bounds[1] is None or count > bounds[1]:
                bounds[1] = count

        chart_options["visualMap"]["min"] = bounds[0]
        chart_options["visualMap"]["max"] = bounds[1]

        extra_script = """
            myChart.setOption({
                series: [{
                    label: {
                        normal: {
                            formatter: function(item) {
                                return abbreviate_number(item.data[2], 3);
                            }
                        }
                    }
                }]
            });
        """

        return self.generate_html(kwargs, chart_options, link_mapping, extra_script=extra_script)
