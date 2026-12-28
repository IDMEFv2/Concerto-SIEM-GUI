var Chord = function (cssid, data) {
    $("#" + cssid).closest(".prewikka-resources-container").on("resize", resize);
    resize();

    function resize() {
        clear();
        data.options.height = $('#' + cssid).height();
        data.options.width = $('#' + cssid).width();
        render_chord(cssid, data);
    }

    function clear () {
        d3.select('#chart-' + cssid).selectAll('svg').remove();
    }

    function render_chord(cssid, data) {
        var width = data.options.width,
            height = data.options.height,
            radius = height / 3 * 1.1,
            keep_tooltip = false;

        var zoom = d3.behavior.zoom()
                .on("zoom", zoomed);

        var fill = d3.scale.category20b();

        var chord = d3.layout.chord()
                .padding(data.options.node_padding)
                .matrix(data.matrix);

        var arc = d3.svg.arc()
                .innerRadius(radius + .6)
                .outerRadius(radius + 20);

        var svg = d3.select('#chart-' + cssid).append("svg")
                .attr("width", width)
                .attr("height", height)
                .append("g")
                .call(zoom)
                .attr("transform", "translate(" + width / 2 + "," + height / 2 + ")")
                .append("g")
                .attr("class", "circle");

        svg
            .append("circle")
            .attr("r", radius + 20)
            .style("fill", "none");

        var g = svg.selectAll("group")
                .data(chord.groups())
                .enter().append("g")
                .attr("class", "group")
                .on("mouseenter", group_tip)
                .on("mouseleave", close_tip);

        g.append("path")
            .style("stroke", "black")
            .style("fill", function(d) { return fill(d.index); })
            .attr("d", arc);

        g.append("text")
            .each(function(d) { d.angle = (d.startAngle + d.endAngle) / 2; })
            .attr("dy", ".35em")
            .style({
                "font-family": "helvetica, arial, sans-serif",
                "font-size": "9px"
            })
            .attr("text-anchor", function(d) {
                return d.angle > Math.PI ? "end" : null;
            })
            .attr("transform", function(d) {
                return "rotate(" + (d.angle * 180 / Math.PI - 90) + ")"
                    + "translate(" + (radius + 26) + ")"
                    + (d.angle > Math.PI ? "rotate(180)" : "");
            })
            .html(function(d) { return data.headers[d.index]; });

        var chordPaths = svg.selectAll("path.chord")
                .data(chord.chords())
                .enter().append("svg:path")
                .attr("class", "chord")
                .style({
                    "stroke": function(d) {
                        return d3.rgb(fill(d.source.index)).darker();
                    },
                    "fill": function(d) {
                        return fill(d.source.index);
                    }
                })
                .attr("d", d3.svg.chord().radius(radius))
                .on("mouseenter", chord_tip)
                .on("mouseleave", close_tip);

        function zoomed() {
            svg.attr("transform", "translate(" + d3.event.translate + ")scale(" + d3.event.scale + ")");
        }

        function close_tip() {
            var entered = false;

            if (!keep_tooltip)
                $("#info-link-" + cssid).css("display", 'none');
            else {
                $("#info-link-" + cssid)
                    .css("pointer-events", "all")
                    .on("mouseenter", function() { entered = true; })
                    .on("mouseleave", function() {
                        keep_tooltip = false;
                        $(this)
                            .css('display', 'none')
                            .css("pointer-events", "none");
                    });
            }

            if (!entered)
                keep_tooltip = false;
        }

        function chord_tip (d) {
            if (keep_tooltip) return;
            keep_tooltip = true;

            var xpos = d3.event.layerX,
                ypos = d3.event.layerY,
                format = d3.format(",f"),
                target_name = data.headers[d.target.index],
                source_name = data.headers[d.source.index];

            if (data.links[source_name])
                var link_source = data.links[source_name][target_name];
            if (data.links[target_name] && target_name != source_name)
                var link_target = data.links[target_name][source_name];

            $("#info-link-" + cssid)
                .css('top', ypos + "px")
                .css('left', xpos + "px")
                .css('display', 'block')
                .css("pointer-events", "all");

            if (link_source)
                $("#info-source-link-" + cssid).html(
                    "<a href=\"" + link_source + "\">" + source_name + " → " + target_name + "</a>"
                );
            else
                $("#info-source-link-" + cssid).html("");

            if (link_target)
                $("#info-target-link-" + cssid).html(
                    "<a href=\"" + link_target + "\">" + target_name + " → " + source_name + "</a>"
                );
            else
                $("#info-target-link-" + cssid).html("");

            $("#info-count-" + cssid).html(format(d.source.value) + " alert(s)");
        }

        function group_tip (d, i) {
            var xpos = d3.event.layerX,
                ypos = d3.event.layerY,
                format = d3.format(",f");

            $("#info-link-" + cssid)
                .css('top', ypos + "px")
                .css('left', xpos + "px")
                .css('display','block');

            $("#info-target-link-" + cssid).html("");
            $("#info-source-link-" + cssid).html(data.headers[d.index]);
            $("#info-count-" + cssid).html(format(d.value) + " alert(s)");
        }
    }

    return this;
};
