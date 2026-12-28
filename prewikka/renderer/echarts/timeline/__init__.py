# -*- coding: utf-8 -*-

""" ECharts line plugin (multiple line) """

from prewikka.renderer import RendererException, RendererNoDataException, RendererUtils
from prewikka import version

from .. import EChartsRenderer


class EChartsTimePlugin(EChartsRenderer):
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__

    def render(self, data, query=None, xlegend=[], scale="linear", **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List containing the data for this chart
        xlegend -- List containing the xAxis legend
        """
        link_mapping = {}

        chart_options = {
            "tooltip": {
                "trigger": "axis",  # Add a tooltip on axis
            },
            "legend": {
                "left": 0,
                "right": 50 if kwargs.get("toolbox", True) else 0,
                "data": []
            },
            "xAxis": [{
                "type": "category",  # Use category for xAxis
                "boundaryGap": self._chart_type == "bar",  # Add a blank border on each side of the axis
                "data": xlegend
            }],
            "yAxis": [{
                "type": "log" if scale == "logarithmic" else "value"
            }],
            "series": []
        }

        rutils = RendererUtils(kwargs)

        for item in data:
            label = rutils.get_label(item.series)
            link_mapping[label] = {}

            if scale == "logarithmic" and any(v <= 0 for v in item.values):
                raise RendererException(_("Non-positive values in logarithmic scale"))

            series = {
                "name": label,
                "type": self._chart_type,
                "smooth": True,
                "connectNulls": True,
                "itemStyle": {  # Use Prewikka's colors
                    "normal": {
                        "color": "#" + rutils.get_color(item.series)
                    }
                },
                "data": item.values,
                "markLine": {
                    "data": [],
                    "label": {
                        "position": "middle"
                    }
                }
            }

            if kwargs.get("stacked"):
                series["stack"] = "stacked"
                series["areaStyle"] = {
                    "normal": {}
                }

            if kwargs.get("average") is True:
                series["markLine"]["data"].append({
                    "type": "average",
                    "name": _("Average")
                })

            if kwargs.get("threshold"):
                series["markLine"]["lineStyle"] = {"color": "red"}
                series["markLine"]["data"].append({"yAxis": kwargs.get("threshold")})

                value_max = max(item.values + [kwargs.get("threshold", 0)])
                if value_max > chart_options["yAxis"][0].get("max", 0):
                    chart_options["yAxis"][0]["max"] = value_max

            chart_options["series"].append(series)

            for i, link in enumerate(item.links):
                link_mapping[label][xlegend[i]] = link

            chart_options["legend"]["data"].append(label)

        if not chart_options["series"]:
            raise RendererNoDataException

        if isinstance(kwargs.get("ylabel"), list) and len(kwargs["ylabel"]) == len(chart_options["series"]):
            for i, series in enumerate(chart_options["series"]):
                series["yAxisIndex"] = i

        return self.generate_html(kwargs, chart_options, link_mapping, True)


class EChartsTimelinePlugin(EChartsTimePlugin):
    """ ECharts line plugin (multiple line) """

    renderer_type = "timeline"
    _chart_type = "line"

    plugin_name = "ECharts : Timeline"
    plugin_description = N_("ECharts Timeline renderer type")


class EChartsTimeareaPlugin(EChartsTimePlugin):
    """ ECharts timearea plugin """

    renderer_type = "timearea"
    _chart_type = "line"

    plugin_name = "ECharts : Timearea"
    plugin_description = N_("ECharts Timearea renderer type")

    def render(self, data, **kwargs):
        return EChartsTimePlugin.render(self, data, stacked=True, **kwargs)


class EChartsTimebarPlugin(EChartsTimePlugin):
    """ ECharts timebar plugin """

    renderer_type = "timebar"
    _chart_type = "bar"

    plugin_name = "ECharts : Timebar"
    plugin_description = N_("ECharts Timebar renderer type")

    def render(self, data, **kwargs):
        return EChartsTimePlugin.render(self, data, stacked=True, **kwargs)
