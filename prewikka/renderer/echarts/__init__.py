# -*- coding: utf-8 -*-

""" ECharts renderer plugin """

import pkg_resources

from prewikka import error, pluginmanager
from prewikka.renderer import COLORS, RendererBackend
from prewikka.utils import html

from prewikka import version

_HTDOCS_DIR = pkg_resources.resource_filename(__name__, 'htdocs')


class EChartsRenderer(RendererBackend):
    """ ECharts renderer plugin """

    renderer_backend = "echarts"
    _echarts_files = []
    _htdocs_dir = _HTDOCS_DIR

    def _get_js_files(self):
        return ["echarts/js/echarts.min.js"] + self._echarts_files

    def generate_html(self, kwargs, options, mapping=None, multiple=False, extra_script=None):
        """ Generate HTML use in all ECharts charts

        Keyword arguments:
        kwargs -- kwargs
        options -- Specific options for the chart
        mapping -- Array use for onclick event (default None)
        multiple -- Multiple series ? (default False)
        """

        title = kwargs.get("title")
        if title:
            options["title"] = [{"title": title, "textStyle": {"fontSize": 14}}]

        legend = kwargs.get("legend")
        if legend and "legend" in options:
            options["legend"]["show"] = legend

        if options.get("scroll", True) and "legend" in options:
            options["legend"]["type"] = "scroll"

        options["animation"] = kwargs.get("animation", True)

        if options.get("tooltip"):
            options["tooltip"]["textStyle"] = {"fontSize": 12}
            options["tooltip"]["confine"] = True  # avoid tooltips being cut off by the widget border

        if "color" not in options:
            options["color"] = ["#" + color for color in COLORS]

        for direction in ("x", "y"):
            axis = options.get("%sAxis" % direction)
            if not axis:
                continue

            for param in ("label", "min", "max"):
                values = kwargs.get(direction + param, [])
                for i, value in enumerate(values if isinstance(values, list) else [values]):
                    key = "name" if param == "label" else param
                    if i >= len(axis):
                        axis.append({key: value})
                    else:
                        axis[i][key] = value

        grid = {
            "containLabel": True,
            "left": 30,
            "right": 30,
            "top": 40,
            "bottom": 20
        }
        grid.update(options.get("grid", {}))
        options["grid"] = grid

        if kwargs.get('toolbox', True):
            options["toolbox"] = {
                "show": True,
                "feature": {
                    "saveAsImage": {
                        "show": True,
                        "title": _("Save"),
                        "lang": [_("Save")]
                    },
                    "restore": {
                        "show": True,
                        "title": _("Restore")
                    }
                }
            }

        htm = """<div></div>"""
        script = """
 $LAB%(js_import)s.wait(function() {
    var size = prewikka_getRenderSize("#%(cssid)s", %(kwargs)s);
    var dom = $("#%(cssid)s").children();
    var color = $("#%(cssid)s").css("color");

    dom.css({width: size[0], height: size[1]});

    $("#%(cssid)s").attr('resizeable', true);

    var myChart = echarts.init(dom[0]);
    var option = %(options)s;

    option.textStyle = {color: color};
    if ( option.legend )
        option.legend.textStyle = {color: color};
    if ( option.title )
        for ( var i = 0; i < option.title.length; i++ )
            option.title[i].textStyle.color = color;
    if ( option.series.label )
        option.series.label.textStyle = {color: color};

    if ( option.series[0].type == 'pie' && option.legend ) {
        option.legend.formatter = function(name) {
            return name.length < 20 ? name : name.slice(0, 17) + "...";
        };
    }

    if ( option.yAxis && option.yAxis[0].type != 'category' ) {
        for ( var i = 0; i < option.yAxis.length; i++ ) {
            option.yAxis[i].axisLabel = {
                formatter: function(value, index) {
                    return abbreviate_number(value, 3);
                }
            };
        }
        option.tooltip.formatter = function(params, ticket, callback) {
            var ret = params[0].axisValue;
            for ( var i = 0; i < params.length; i++ ) {
                var label = params[i].value === undefined ? '-' : abbreviate_number(params[i].value, 3, option.yAxis[option.series[i].yAxisIndex || 0].name);
                var name = params[i].seriesName;

                // See ECharts isNameSpecified()
                if ( !(name && name.indexOf('series\0')) )
                    name = '';
                ret += '<br/>' + params[i].marker + (name ? name + ' : ' : '') + label;
            }
            return ret;
        };
    }

    myChart.setOption(option);
    myChart.multiple = %(multiple)s;
    $("#%(cssid)s").on('resize', function() {
        myChart.resize();
    });

    prewikka_resource_register({
        destroy: function() { myChart.dispose(); },
        container: $('#%(cssid)s')
    });
 """ % {
            "cssid": kwargs["cssid"],
            "js_import": "".join('.script("%s")' % filename for filename in self._get_js_files()),
            "kwargs": html.escapejs(kwargs),
            "options": html.escapejs(options),
            "multiple": html.escapejs(multiple)
        }

        if mapping:
            script += """
    myChart.on("click", function(event) {
        var mapping = %s;
        var value = this.multiple ? mapping[event.seriesName][event.name] : mapping[event.name];
        if ( value != undefined ) {
            prewikka_ajax({context: "tab", url: value});
        }
    });
""" % html.escapejs(mapping)

        if extra_script:
            script += extra_script

        script += """
 });
"""

        return {"html": htm, "script": script}


class EChartsPlugin(pluginmanager.PluginPreload):
    """ ECharts plugin informations"""

    plugin_name = "ECharts renderer"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("ECharts renderer backend")
    plugin_htdocs = (("echarts", _HTDOCS_DIR),)
