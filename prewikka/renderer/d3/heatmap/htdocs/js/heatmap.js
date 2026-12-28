var Heatmap = function(container, data) {
    $(container).closest(".prewikka-resources-container").on("resize", resize);
    resize();

    function resize() {
        clear();
        render_heatmap(container, data);
    }

    function clear () {
        d3.select(container).selectAll('svg').remove();
    }

    function render_heatmap(container, data) {
        var size = prewikka_getRenderSize(container, data.options);

        var xnum = data.options.xlegend.length,
            ynum = data.options.ylegend.length;

        var margin = { "top": 25,
                       "left": d3.max(data.options.ylegend, function (d) {
                           return String(d).length;
                       }) * 10 + 40, // + 40 for the y axis label
                       "right": 40
                     },
            width = size[0] - margin.left - margin.right,
            gridSize = Math.floor(width / xnum),
            /*
             * margin.top * 4:
             * 1 for the x axis label
             * 1 for the x axis ticks
             * 1 for the margin between the grid and the legend
             * 1 for the legend itself
             */
            height = ynum * gridSize + margin.top * 4,
            colors = ["#5E4FA2","#3288BD","#66C2A5","#ABDDA4","#E6F598","#F6FAAA",
                      "#FEE08B","#FDAE61","#F46D43","#D53E4F","#9E0142"],
            legendElementWidth = (width - gridSize) / colors.length;

        var svg = d3.select(container).append("svg")
                .attr("width", width + margin.left)
                .attr("height", height)
                .append("g")
                .attr("transform", "translate(" + margin.left + "," + margin.top * 2 + ")")
                .style("font", "12px sans-serif");

        var yticks = svg.selectAll(".yticks")
                .data(data.options.ylegend)
                .enter().append("text")
                .text(function (d) { return d; })
                .attr("x", 0)
                .attr("y", function (d, i) { return i * gridSize; })
                .style("text-anchor", "end")
                .attr("transform", function() {
                    var y = data.options.yalign ? 6 : gridSize / 1.5;
                    return "translate(-6, " + y + ")";
                })
                .attr("class", "ytick mono axis");

        var ylabel = svg.append("text")
                .attr("class", "ylabel")
                .text(data.options.ylabel)
                .attr("x", -(ynum * gridSize) / 2)
                .attr("y", -(margin.left - 20))
                .attr("transform", "rotate(-90)")
                .style({
                    "text-anchor": "end",
                    "font-size": "16px",
                    "font-weight": "bold"
                });

        var xticks = svg.selectAll(".xticks")
                .data(data.options.xlegend)
                .enter().append("text")
                .text(function(d) { return d; })
                .attr("x", function(d, i) { return i * gridSize; })
                .attr("y", 0)
                .style("text-anchor", "middle")
                .attr("transform", function() {
                    var x = data.options.xalign ? 6 : gridSize / 2;
                    return "translate(" + x + ", -6)";
                })
                .attr("class", "xtick mono axis");

        var xlabel = svg.append("text")
                .attr("class", "xlabel")
                .text(data.options.xlabel)
                .attr("x", width / 2)
                .attr("y", -margin.top)
                .style("text-anchor", "end")
                .style({
                    "text-anchor": "end",
                    "font-size": "16px",
                    "font-weight": "bold"
                });

        var fillData = [];
        for (var y = 0; y < ynum; ++y)
            for (var x = 0; x < xnum; ++x) {
                if (data[y] && x in data[y]) {
                    fillData.push({
                        'y': y,
                        'x': x,
                        'value': data[y][x]
                    });
                } else {
                    fillData.push({
                        'y': y,
                        'x': x,
                        'value': 0
                    });
                }
            }

        var colorScale = d3.scale.quantile()
                .domain([0,
                         d3.mean(fillData, function(d) { return d.value; }),
                         Math.max(d3.max(fillData, function (d){ return d.value; }),
                                  colors.length)
                        ])
                .range(colors);

        var heatMap = svg.selectAll(".hour")
                .data(fillData)
                .enter().append("rect")
                .attr("x", function(d) { return d.x * gridSize; })
                .attr("y", function(d) { return d.y * gridSize; })
                .attr("rx", 4)
                .attr("ry", 4)
                .attr("class", "hour bordered")
                .attr("width", gridSize)
                .attr("height", gridSize)
                .style({
                    "fill": function(d) { return colorScale(d.value); },
                    "stroke": "#E6E6E6",
                    "stroke-width": "2px"
                });

        heatMap.append("title").text(function(d) { return d.value; });

        var legend = svg.selectAll(".legend")
                .data([0].concat(colorScale.quantiles()), function(d, i) {
                    if (d <= i) return i;
                    return d;
                })
                .enter().append("g")
                .attr("class", "legend");

        legend.append("rect")
            .attr("x", function(d, i) {
                return legendElementWidth * i;
            })
            .attr("y", Math.floor(width / xnum) * ynum + margin.top)
            .attr("width", legendElementWidth)
            .attr("height", 20)
            .style("fill", function(d, i) { return colors[i]; });

        legend.append("text")
            .attr("class", "mono")
            .text(function(d) { return "≥ " + Math.round(d); })
            .attr("x", function(d, i) {
                return legendElementWidth * i;
            })
            .attr("y", Math.floor(width / xnum) * ynum + margin.top + 15)
            .style({
                "fill": "#fff",
                "text-shadow": "0 1px 0 #000, 1px 0 0 #000, 0 -1px 0 #000, -1px 0 0 #000"
            });
    }

        return this;
};
