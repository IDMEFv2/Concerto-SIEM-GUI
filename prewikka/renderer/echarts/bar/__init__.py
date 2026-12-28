# -*- coding: utf-8 -*-

""" ECharts bar plugin """

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsBarPlugin(EChartsRenderer):
    """ ECharts bar plugin """

    renderer_type = "bar"

    plugin_name = "ECharts : Bar"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts Bar renderer type")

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
        axis = ["xAxis", "yAxis"]
        if kwargs.get("horizontal"):
            axis.reverse()

        chart_options = {
            "tooltip": {
                "trigger": "axis",  # Add a tooltip on axis
            },
            axis[0]: [{
                "type": "category",  # Use category for xAxis
                "data": []
            }],
            axis[1]: [{
                "type": "value",  # Use value for yAxis
            }],
            "series": [{
                "type": "bar",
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
                        "color": "#" + rutils.get_color(value, True)
                    }
                }
            })
            chart_legend.append(label)
            link_mapping[label] = link

        if not chart_data:
            raise RendererNoDataException

        chart_options["series"][0]["data"] = chart_data
        chart_options[axis[0]][0]["data"] = chart_legend

        # Adjust the size of the grid for horizontal-bar
        # Echarts don't automatically set the grid size option in accord with
        # the labels size
        # 128px is the size to properly display "yyyy-mm-dd hh:mm:ss"
        if kwargs.get("horizontal"):
            chart_options["grid"] = {"x": 128}

        return self.generate_html(kwargs, chart_options, link_mapping)


class EChartsHorizontalBarPlugin(EChartsBarPlugin):
    """ ECharts horizontal bar plugin """

    renderer_type = "horizontal-bar"

    plugin_name = "ECharts : Horizontal Bar"
    plugin_description = N_("ECharts Horizontal Bar renderer type")

    def render(self, data, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, value, link), ]
        """

        return EChartsBarPlugin.render(self, data, horizontal=True, **kwargs)
