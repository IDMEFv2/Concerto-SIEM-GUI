<%inherit file="/prewikkapro/views/statistics/templates/widgetedition.mak" />

<%block name="form_options">
  <div class="form-group">
    <label for="graph-unit" class="col-sm-3 control-label input-sm">${ _("Unit:") }</label>
    <div class="col-sm-9">
      <select id="graph-unit" class="form-control input-sm">
        % for unit in (N_("hour"), N_("day"), N_("month"), N_("year")):
        <option value="${ unit }" ${ selected(unit == widget.get('unit')) }>${ _(unit) }</option>
        % endfor
      </select>
    </div>
  </div>
</%block>
