# -*- coding: utf-8 -*-

""" ECharts radar plugin """

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsRadarPlugin(EChartsRenderer):
    """ ECharts radar plugin """

    renderer_type = "radar"

    plugin_name = "ECharts : Radar"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Radar renderer type")

    def render(self, data, query=None, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """

        chart_legend = []
        link_mapping = {}
        max_value = 0

        rutils = RendererUtils(kwargs)

        chart_options = {
            "tooltip": {
                "trigger": "axis",  # Add a tooltip on axis
                "formatter": _("{d}: {c}")  # (eg. 127.0.0.1 : 5)
            },
            "polar": [{"indicator": []}],  # Legend
            "series": [{
                "type": "radar",
                "itemStyle": {  # Use Prewikka's colors
                    "normal": {
                        "color": "#" + rutils.get_color(0)
                    }
                },
                "data": [{"value": []}]
            }]
        }

        for count, value, link in data[0]:
            label = rutils.get_label(value)
            chart_options["series"][0]["data"][0]["value"].append(count)
            chart_legend.append(label)
            if max_value < count:
                max_value = count

            link_mapping[label] = link

        if not chart_legend:
            raise RendererNoDataException

        for legend in chart_legend:
            chart_options["polar"][0]["indicator"].append({"text": legend,
                                                           "max": max_value})

        return self.generate_html(kwargs, chart_options, link_mapping)
