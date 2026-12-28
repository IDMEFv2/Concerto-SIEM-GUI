# -*- coding: utf-8 -*-

from prewikka.localization import format_number
from prewikka.renderer import RendererNoDataException
from prewikka.resource import HTMLNode, HTMLSource
from prewikka import version

from .. import BootstrapRenderer


class BootstrapNumberPlugin(BootstrapRenderer):
    renderer_type = "number"

    plugin_name = "Bootstrap: Number"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Bootstrap number renderer type")

    def render(self, data, query=None, **kwargs):
        if data is None:
            raise RendererNoDataException

        binary = kwargs.get("binary", False)
        short = kwargs.get("short", False)
        value = format_number(data.values, short=short, binary=binary)
        font = kwargs.get("font_size", "3em")
        return {
            'html': HTMLSource("<div class='text-center-vh'><p style='font-size: %s;'>%s</p><p>%s</p></div>") % (
                font, HTMLNode("a", value, href=data.links) if data.links else value,
                kwargs.get("subtitle") or ""
            ),
            'script': """$("#%(cssid)s").attr('resizeable', 'auto');""" % {'cssid': kwargs['cssid']}
        }
