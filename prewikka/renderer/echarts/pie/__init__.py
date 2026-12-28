# -*- coding: utf-8 -*-

""" ECharts pie plugin """

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsCircularPlugin(EChartsRenderer):
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__

    def render(self, data, query=None, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """

        rutils = RendererUtils(kwargs)
        link_mapping = {}

        chart_options = {
            "title": [],
            "tooltip": {
                "trigger": "item",  # Add a tooltip on item
                "formatter": _("<b>{b}</b><br/>{c} ({d}%)")  # (eg. 127.0.0.1 : 5 (2%))
            },
            "legend": {
                "left": 0,
                "right": 50 if kwargs.get("toolbox", True) else 0,
                "data": []
            },
            "series": [],
        }

        positions = ["%d%%" % (100 * (i + 1) / (len(data) + 1)) for i in range(len(data))]

        for i, d in enumerate(data):
            if kwargs.get("subtitle"):
                chart_options["title"].append({
                    "text": kwargs["subtitle"][i],
                    "x": positions[i],
                    "textAlign": "center",
                    "textStyle": {
                        "fontSize": 14
                    }
                })

            series = {
                "type": "pie",
                "radius": kwargs.get("radius", "60%"),
                "center": [positions[i], "50%"],
                "data": [],
                "itemStyle": {
                    "emphasis": {
                        "shadowBlur": 10,
                        "shadowColor": "rgba(0, 0, 0, 0.5)"
                    }
                },
                "label": {
                    "normal": {
                        "show": len(data) == 1,
                        "formatter": "{d}%",
                        "textStyle": {
                            "fontFamily": "Arial"
                        }
                    },
                    "emphasis": {
                        "textStyle": {
                            "fontFamily": "Arial",
                            "fontWeight": "bold"
                        }
                    }
                }
            }
            for count, value, link in d:
                label = rutils.get_label(value)
                series["data"].append({
                    "name": label,
                    "value": count,
                    "itemStyle": {  # Use Prewikka's colors
                        "normal": {
                            "color": "#" + rutils.get_color(value),
                            "label": {
                                "show": kwargs.get('label', True)
                            },
                            "labelLine": {
                                "show": kwargs.get('labelLine', True)
                            },
                        }
                    }
                })
                chart_options["legend"]["data"].append(label)
                link_mapping[label] = link

            series["data"] = reversed(series["data"])
            chart_options["series"].append(series)

        if not chart_options["legend"]["data"]:
            raise RendererNoDataException

        return self.generate_html(kwargs, chart_options, link_mapping)


class EChartsPiePlugin(EChartsCircularPlugin):
    """ ECharts pie plugin """

    renderer_type = "pie"

    plugin_name = "ECharts : Pie"
    plugin_description = N_("ECharts Pie renderer type")


class EChartsDoughnutPlugin(EChartsCircularPlugin):
    """ ECharts doughnut plugin """

    renderer_type = "doughnut"

    plugin_name = "ECharts : Doughnut"
    plugin_description = N_("ECharts Doughnut renderer type")

    def render(self, data, **kwargs):
        return EChartsCircularPlugin.render(self, data, radius=["50%", "70%"], **kwargs)
