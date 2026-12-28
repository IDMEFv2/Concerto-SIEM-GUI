# -*- coding: utf-8 -*-

""" ECharts polar plugin """

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsPolarPlugin(EChartsRenderer):
    """ ECharts polar plugin """

    renderer_type = "polar"

    plugin_name = "ECharts : Polar"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Polar renderer type")

    def render(self, data, query=None, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """

        rutils = RendererUtils(kwargs)
        chart_data = []
        chart_legend = []
        link_mapping = {}

        chart_options = {
            "tooltip": {
                "trigger": "item",  # Add a tooltip on item
                "formatter": _("{b}: {c} ({d}%)")  # (eg. 127.0.0.1: 5 (2%))
            },
            "legend": {  # Add a legend on the left
                "orient": "vertical",
                "x": "left",
                "data": []
            },
            "series": [{
                "type": "pie",
                "radius": "60%",  # Relative to the container's size
                "roseType": "area",  # Nightingale's rose diagram
                "data": []
            }]
        }

        for count, value, link in data[0]:
            label = rutils.get_label(value)
            chart_data.append({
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

            chart_legend.append(label)
            link_mapping[label] = link

        if not chart_data:
            raise RendererNoDataException

        chart_options["series"][0]["data"] = chart_data
        chart_options["legend"]["data"] = chart_legend

        return self.generate_html(kwargs, chart_options, link_mapping)
