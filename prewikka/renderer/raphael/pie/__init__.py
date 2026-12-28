# -*- coding: utf-8 -*-

import pkg_resources

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka.utils import html
from prewikka import version

from .. import RaphaelRenderer


class RaphaelPiePlugin(RaphaelRenderer):
    renderer_type = "pie"

    plugin_name = "Raphael : Pie"
    plugin_author = "Jérôme Soyer"
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Raphael.js Pie renderer type")
    plugin_htdocs = (("raphael-pie", pkg_resources.resource_filename(__name__, 'htdocs')),)

    def render(self, data, query=None, **kwargs):
        rutils = RendererUtils(kwargs)
        raphael_data = {}
        labels = []
        colors = []

        try:
            # Sorting is necessary to associate the right colors to the sectors
            # See https://github.com/DmitryBaranovskiy/g.raphael/issues/97
            count, values, links = zip(*sorted(data[0], key=lambda x: x[0], reverse=True))
        except ValueError:
            raise RendererNoDataException

        for value in values:
            labels.append(rutils.get_label(value))
            colors.append("#" + rutils.get_color(value))

        raphael_data["values"] = count
        raphael_data["options"] = options = kwargs

        options["minPercent"] = 0.01
        options["legendpos"] = "east"
        options["legend"] = labels
        options["colors"] = colors
        options["href"] = links

        options.update(kwargs)

        script = """
$LAB.script("%s", "raphael/js/g.raphael-min.js", "raphael-pie/js/g.pie-min.js", "raphael-pie/js/pie.js").wait(function() {
        RaphaelPie("#%s", %s);
});
""" % (self._raphael_js_filename, kwargs["cssid"], html.escapejs(raphael_data))

        return {'script': script}
