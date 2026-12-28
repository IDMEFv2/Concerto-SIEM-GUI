# -*- coding: utf-8 -*-

from prewikka import error, pluginmanager
from prewikka.renderer import RendererBackend
from prewikka import version


class BootstrapRenderer(RendererBackend):
    renderer_backend = "bootstrap"


class BootstrapPlugin(pluginmanager.PluginBase):
    plugin_name = "Bootstrap renderer"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Bootstrap renderer backend")
