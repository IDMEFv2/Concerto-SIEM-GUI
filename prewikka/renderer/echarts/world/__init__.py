# -*- coding: utf-8 -*-

""" ECharts world map plugin """

import csv
import os
import pkg_resources
from io import open

from prewikka.renderer import RendererNoDataException
from prewikka import version

from .. import EChartsRenderer


def _generate_country_table():
    """
    Generate a table with countries names and countries codes based on ISO-3166-2
    (https://en.wikipedia.org/wiki/ISO_3166).

    :return: a dict with "code: country"
    :rtype: dict
    """
    # country.csv is stored in echarts and not echarts/world
    htdocs = pkg_resources.resource_filename(__name__.rsplit('.', 1)[0], 'htdocs')
    csv_path = os.path.join(htdocs, 'country.csv')

    country_table = {}
    with open(csv_path, 'r', encoding='utf-8') as country_file:
        for name, alpha_2, country_code, echarts_name in csv.reader(country_file):
            country_table[alpha_2] = echarts_name or name

    return country_table


COUNTRY_TABLE = _generate_country_table()


class EChartsWorldPlugin(EChartsRenderer):
    """ ECharts world map plugin """

    renderer_type = "world"
    _echarts_files = ["echarts/js/chart/world.js"]

    plugin_name = "ECharts : WorldMap"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts WorldMap renderer type")

    def render(self, data, query=None, **kwargs):
        """ Return the HTML for this chart

        Keyword arguments:
        data -- List of tuple containing the data for this chart
                [(count, country, link), ]
        """

        link_mapping = {}

        chart_options = {
            "tooltip": {
                "trigger": "item",   # Add a tooltip on item
                "formatter": _("{b}: {c}")  # (eg. China: 5)
            },
            "dataRange": {
                "min": 0,  # Add the filter on the right
                "max": 0,
                "text": [
                    _("High"),
                    _("Low")
                ],
                "realtime": False,
                "calculable": True,
                "color": [
                    'orangered',
                    'yellow',
                    'lightskyblue'
                ]
            },
            "series": [{
                "type": "map",
                "mapType": "world",
                "roam": kwargs.get("zoom", False),  # Allow zoom
                "itemStyle": {  # Add label on hover
                    "emphasis": {
                        "label": {
                            "show": True
                        }
                    }
                },
                "data": []
            }]
        }

        for count, series, link in data[0]:
            value = series[0]

            if value not in COUNTRY_TABLE:
                continue

            chart_options["series"][0]["data"].append({
                "name": COUNTRY_TABLE[value],
                "value": count
            })

            if chart_options["dataRange"]["max"] < count:
                chart_options["dataRange"]["max"] = count

            link_mapping[COUNTRY_TABLE[value]] = link

        if not chart_options["series"][0]["data"]:
            raise RendererNoDataException

        return self.generate_html(kwargs, chart_options, link_mapping)
