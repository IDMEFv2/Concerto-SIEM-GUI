# -*- coding: utf-8 -*-

from prewikka.localization import format_value
from prewikka.renderer import RendererNoDataException, RendererUtils
from prewikka.resource import HTMLNode
from prewikka.utils.html.helpers import POPOVER_HTML
from prewikka import version

from .. import BootstrapRenderer


class BootstrapTablePlugin(BootstrapRenderer):
    renderer_type = "table"

    plugin_name = "Bootstrap: Table"
    plugin_author = version.__author__
    plugin_license = version.__license__
    plugin_version = version.__version__
    plugin_copyright = version.__copyright__
    plugin_description = N_("Bootstrap table renderer type")

    def _build_head(self, headers):
        cells = [HTMLNode("th", _(header)) for header in headers]
        return HTMLNode("tr", *cells)

    def _build_body(self, data, query, **kwargs):
        rows = []
        paths = query[0].paths
        rutils = RendererUtils(kwargs)

        for count, series, link in data[0]:
            cells = []
            for i, value in enumerate(series):
                label = rutils.get_label((value,))
                links = []
                if paths:
                    links = list(env.linkmanager.get_links(paths[i], label))
                elif i == 0:
                    links = [HTMLNode("a", _(kwargs.get("label", "Details")), href=link)]
                if links:
                    content = HTMLNode("a", label, **{
                        "data-toggle": "popover",
                        "data-container": "#main",
                        "data-placement": "bottom",
                        "data-content": '<span class="popup-menu">%s</span>' % "".join(text_type(l) for l in links),
                        "data-html": "true",
                        "data-template": POPOVER_HTML,
                    })
                else:
                    content = label
                cells.append(HTMLNode("td", content))

            if query[0].aggregation:
                text = format_value(count)
                content = HTMLNode("a", text, href=link) if link else text
                cells.append(HTMLNode("td", content))

            rows.append(HTMLNode("tr", *cells))

        return HTMLNode(None, *rows)

    def render(self, data, query, **kwargs):
        if not data[0]:
            raise RendererNoDataException

        columns = kwargs.get("columns")
        if not columns:
            paths = query[0].paths
            if len(paths) > 1:
                type_ = env.dataprovider.guess_datatype(paths)
                common_paths = {path: label for label, path in env.dataprovider.get_common_paths(type_)}
                columns = [common_paths.get(path, path) for path in paths]
            else:
                columns = [N_("Label")]

            if query[0].aggregation:
                columns.append(N_("Value"))

        htm = """
<div class="scrollable">
  <table class='table table-condensed table-striped'>
    <thead>
      %(head)s
    </thead>
    <tbody>
      %(body)s
    </tbody>
  </table>
</div>
        """ % {'head': self._build_head(columns),
               'body': self._build_body(data, query, **kwargs)}

        script = """
_initialize_components("#%(cssid)s");
$("#%(cssid)s").attr('resizeable', 'auto');
        """ % {'cssid': kwargs['cssid']}

        return {'html': htm, 'script': script}
