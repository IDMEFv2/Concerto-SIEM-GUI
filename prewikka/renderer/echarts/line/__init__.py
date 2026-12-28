# -*- coding: utf-8 -*-

""" ECharts line plugin """

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsLinePlugin(EChartsRenderer):
    """ ECharts line plugin """

    renderer_type = "line"

    plugin_name = "ECharts : Line"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Line renderer type")

    def render(self, data, query=None, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """

        chart_data = []
        chart_legend = []
        link_mapping = {}

        rutils = RendererUtils(kwargs)

        chart_options = {
            "tooltip": {
                "trigger": "axis",  # Add a tooltip on axis
            },
            "xAxis": [{
                "type": "category",  # Use category for xAxis
                "boundaryGap": False,  # Remove the blank border on each side of the axis
                "data": []
            }],
            "yAxis": [{
                "type": "value",  # Use value for yAxis
            }],
            "series": []
        }

        for count, value, link in data[0]:
            label = rutils.get_label(value)
            chart_data.append(count)
            chart_legend.append(label)
            link_mapping[label] = link

        if not chart_data:
            raise RendererNoDataException

        chart_options["series"].append({
            "type": "line",
            "itemStyle": {  # Use Prewikka's colors
                "normal": {
                    "color": "#" + rutils.get_color(0)
                }
            },
            "data": chart_data})

        chart_options["xAxis"][0]["data"] = chart_legend

        return self.generate_html(kwargs, chart_options, link_mapping)
