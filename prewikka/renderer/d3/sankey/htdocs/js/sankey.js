var Sankey = function(cssid, data) {
    $("#" + cssid).closest(".prewikka-resources-container").on("resize", resize);
    resize();

    function resize() {
        clear();
        data.options.height = $('#' + cssid).height();
        data.options.width = $('#' + cssid).width();
        render_sankey(cssid, data);
    }

    function clear () {
        d3.select('#chart-' + cssid).selectAll('svg').remove();
    }

    function render_sankey(cssid, data) {
        var width = data.options.width,
            height = data.options.height;

        var formatNumber = d3.format(",.0f"),
            format = function(d) { return formatNumber(d) + " alert(s)"; },
            color = d3.scale.category20();

        var svg = d3.select('#chart-' + cssid).append("svg")
                .attr("width", width)
                .attr("height", height)
                .style("font", "10px sans-serif");

        var sankey = d3.sankey()
                .nodeWidth(15)
                .nodePadding(5)
                .size([width, height]);

        var path = sankey.link();

        sankey
            .nodes(data.nodes)
            .links(data.links)
            .columnTitles(data.options.column_titles)
            .layout(data.nodes.length);

        var titles = svg.append("g").selectAll(".title")
                .data(data.options.column_titles)
                .enter().append("text")
                .text(function(d) { return d.text; })
                .attr("x", function(d) { return d.x; })
                .attr("y", function(d) { return d.y; })
                .style("text-anchor", function(d, i) {
                    if (i == 0) return "start";
                    if (i == data.options.column_titles.length - 1) return "end";
                    return "middle";
                });

        var link = svg.append("g").selectAll(".link")
                .data(data.links)
                .enter().append("path")
                .attr("class", "link")
                .attr("d", path)
                .style({
                    "stroke": "#000",
                    "stroke-width": function(d) {
                        return Math.max(1, d.dy);
                    },
                    "stroke-opacity": .2,
                    "fill": "none"
                })
                .on('mouseover', function(d) {
                    d3.select(this).style("stroke-opacity", .5);
                })
                .on('mouseout', function(d) {
                    d3.select(this).style("stroke-opacity", .2);
                })
                .sort(function(a, b) { return b.dy - a.dy; });

        link.append("title")
            .text(function(d) {
                return d.source.name + " → " + d.target.name + "\n" + format(d.value);
            });

        var node = svg.append("g").selectAll(".node")
                .data(data.nodes)
                .enter().append("g")
                .attr("class", "node")
                .attr("transform", function(d) {
                    return "translate(" + d.x + "," + d.y + ")";
                })
                .call(d3.behavior.drag()
                      .origin(function(d) { return d; })
                      .on("dragstart", function() {
                          this.parentNode.appendChild(this);
                      })
                      .on("drag", dragmove));

        node.append("rect")
            .attr("height", function(d) { return d.dy; })
            .attr("width", sankey.nodeWidth())
            .style({
                "fill": function(d) {
                    return d.color = color(d.name);
                },
                "fill-opacity": .9,
                "stroke": function(d) { return d3.rgb(d.color).darker(2); }
            })
            .append("title")
            .text(function(d) { return d.name + "\n" + format(d.value); });

        node.append("text")
            .attr("x", -6)
            .attr("y", function(d) { return d.dy / 2; })
            .attr("dy", ".35em")
            .attr("text-anchor", "end")
            .attr("transform", null)
            .text(function(d) { return d.name; })
            .filter(function(d) { return d.x < width / 2; })
            .attr("x", 6 + sankey.nodeWidth())
            .attr("text-anchor", "start");

        function dragmove(d) {
            d.x = Math.max(0, Math.min(width - d.dx, d3.event.x));
            d.y = Math.max(0, Math.min(height - d.dy, d3.event.y));
            d3.select(this).attr("transform", "translate(" + d.x + "," + d.y + ")");
            sankey.relayout();
            link.attr("d", path);
        }
    }

    return this;
};
