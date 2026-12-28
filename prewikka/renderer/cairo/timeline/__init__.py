from __future__ import absolute_import, division, print_function, unicode_literals

from collections import OrderedDict

from prewikka.renderer import RendererUtils
from prewikka import version

from .. import CairoRenderer, cairoplot


class CairoTimelinePlugin(CairoRenderer):
    renderer_type = "timeline"

    plugin_name = "Cairo : Timeline"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Cairo Timeline renderer type")

    def render(self, data, query=None, **kwargs):
        CairoRenderer.render(self, kwargs)

        colors = []
        values = OrderedDict()
        rutils = RendererUtils(kwargs)

        for i in data:
            label = rutils.get_label(i.series)[:25]
            values.setdefault(label, []).extend(value or 0 for value in i.values)
            colors.append(self.hex2rgb(rutils.get_color(i.series)))

        return self.generate_html(lambda filename: cairoplot.dot_line_plot(
            filename, values, kwargs["width"], kwargs["height"], border=0, axis=True, grid=True,
            x_labels=kwargs["xlegend"], series_legend=True, series_colors=colors
        ))
