var RaphaelPie = function(container, data) {
        var size = prewikka_getRenderSize(container, data.options);

        var r = Raphael($(container).get(0), size[0], size[1]);

        var pie = r.piechart(size[0] / 3, size[1] / 2, Math.min(size[0], size[1]) / 3, data["values"], data["options"]);

        //We will adjust UI when mouse over the chart sector

        pie.hover(function () {
                this.sector.stop();
                this.sector.scale(1.1, 1.1, this.cx, this.cy);

                if ( this.label ) {
                        this.label[0].stop();
                        this.label[0].attr({r: 7.5});
                        this.label[1].attr({"font-weight": 800});
                }
        }, function () {
                this.sector.animate({ transform: 's1 1 ' + this.cx + ' ' + this.cy }, 500, "bounce");

                if (this.label) {
                        this.label[0].animate({r: 5}, 500, "bounce");
                        this.label[1].attr({"font-weight": 400});
                }
        });
};
