from __future__ import absolute_import, division, print_function, unicode_literals

from collections import OrderedDict

from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka import version

from .. import CairoRenderer, cairoplot


class CairoPiePlugin(CairoRenderer):
    renderer_type = "pie"

    plugin_name = "Cairo : Pie"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Cairo Pie renderer type")

    def render(self, data, query=None, **kwargs):
        CairoRenderer.render(self, kwargs)

        color = []
        total = 0
        share = 0
        cdata = OrderedDict()
        rutils = RendererUtils(kwargs)

        data = list(data)
        if not data[0]:
            raise RendererNoDataException

        for count, value, links in data[0]:
            total += count

        if total:
            share = 100.0 / total

        for count, value, links in data[0]:
            label = rutils.get_label(value)
            cdata["%s (%d, %.2f%%)" % (label, count, share * count)] = count
            color.append(self.hex2rgb(rutils.get_color(value)))

        return self.generate_html(lambda filename: cairoplot.pie_plot(
            filename, cdata, kwargs["width"], kwargs["height"], background=None, colors=color
        ))
