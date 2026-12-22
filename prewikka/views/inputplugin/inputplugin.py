import pkg_resources
from datetime import datetime, timezone
import requests
import json
from prewikka import database, template, view, error, mainmenu, response
from prewikka.dataprovider import Criterion
import base64
import time

class InputPluginDatabase(database.DatabaseHelper):
    def get_files(self, fileid = None):
        q = "SELECT id, list_name, list_content FROM Prewikka_inputplugin"
        if fileid is not None:
            q = q + " WHERE id = %s"
            rows = self.query(q, fileid)
        else:
            rows = self.query(q)
        return list(rows)

    def add_file(self, a , b):
        env.log.warning(b)
        try:
            js = json.loads(b)
        except:
            raise error.PrewikkaUserError(N_("Wrong file format 1"), N_("Wrong file format"))
        env.log.warning(js)
        env.log.warning(type(js))
        env.log.warning(isinstance(js, list))
        env.log.warning(isinstance(js, object))
        if isinstance(js, list):
            if "Version" in js[0] and js[0]["Version"].startswith('2.'):
                data = js
            else:
                raise error.PrewikkaUserError(N_("Wrong file format 2"), N_("Wrong file format"))
        elif isinstance(js, object):
            if "Version" in js and js["Version"].startswith('2.'):
                data = [js]
            else:
                raise error.PrewikkaUserError(N_("Wrong file format 3"), N_("Wrong file format"))
        else:
            raise error.PrewikkaUserError(N_("Wrong file format 4"), N_("Wrong file format"))

        self.query("INSERT INTO Prewikka_inputplugin (list_name, list_content) VALUES (%s, %s)",a, json.dumps(data))

    def delete_file(self, file_id):
        self.query("DELETE FROM Prewikka_inputplugin WHERE id = %s", file_id)

class InputPluginView(view.View):
    plugin_htdocs = (("inputplugin", pkg_resources.resource_filename(__name__, 'htdocs')),)
    _db = InputPluginDatabase()

    def __init__(self):
        view.View.__init__(self)

    def insert_idmefv2(self, idmefv2):
        url = "http://logstash:4690"
        resp = requests.post(url, headers={"Content-Type": "application/json"}, data=json.dumps(idmefv2))

    @view.route("/inputplugin", methods=["GET"], permissions=[N_("IDMEFV2_VIEW")])
    def inputplugin(self):
        dset = template.PrewikkaTemplate(__name__, "templates/inputplugin.mak").dataset()
        dset["idmefv2files"] = self._db.get_files()
        return dset.render()

    @view.route("/inputplugin/add_file", methods=["POST"], permissions=[N_("IDMEFV2_VIEW")])
    def inputplugin_add_file(self):
        self._db.add_file(env.request.parameters["file"].filename, env.request.parameters["file"].value)
        return response.PrewikkaResponse({"type": "reload", "target": "view"})

    @view.route("/inputplugin/delete_file", methods=["POST"], permissions=[N_("IDMEFV2_VIEW")])
    def inputplugin_delete_file(self):
        self._db.delete_file(env.request.parameters["selfile"].split('_')[0])
        return response.PrewikkaResponse({"type": "reload", "target": "view"})

    @view.route("/inputplugin/run_file", methods=["POST"], permissions=[N_("IDMEFV2_VIEW")])
    def inputplugin_run_file(self):
        data = self._db.get_files(env.request.parameters["selfile"].split('_')[0])
        step = int(env.request.parameters.get("step_time"))
        if step < 0 or step > 100000:
            step = 0
        for js in json.loads(data[0][2]):
            if env.request.parameters.get("create_time"):
                FMT = "%Y-%m-%dT%H:%M:%SZ"
                def parse_utc(ts: str) -> datetime:
                    return datetime.fromisoformat(ts.replace("Z", "+00:00")).replace(tzinfo=timezone.utc)
                old_time = js["CreateTime"]
                new_create_time = datetime.now(timezone.utc).strftime(FMT)
                js["CreateTime"] = new_create_time
                delta = parse_utc(new_create_time) - parse_utc(old_time)
                for i in ["StartTime", "EndTime","ReportTime"]:
                    if i in js and js[i]:
                        new_start_time = parse_utc(js[i]) + delta
                        js[i] = new_start_time.strftime(FMT)
            self.insert_idmefv2(js)
            time.sleep(step/1000)
        return response.PrewikkaResponse({"type": "reload", "target": "view"})

    @view.route("/inputplugin/run_step", methods=["GET"], permissions=[N_("IDMEFV2_VIEW")])
    def inputplugin_run_step(self):
        data = self._db.get_files(env.request.parameters["selfile"].split('_')[0])
        n_step = int(env.request.parameters.get("n_step"))-1
        i = json.loads(data[0][2])
        if n_step < 0 or n_step > len(i):
            return response.PrewikkaResponse({"type": "reload", "target": "view"})
        if env.request.parameters.get("create_time"):
            FMT = "%Y-%m-%dT%H:%M:%SZ"
            def parse_utc(ts: str) -> datetime:
                return datetime.fromisoformat(ts.replace("Z", "+00:00")).replace(tzinfo=timezone.utc)
            old_time = i[n_step]["CreateTime"]
            new_create_time = datetime.now(timezone.utc).strftime(FMT)
            i[n_step]["CreateTime"] = new_create_time
            delta = parse_utc(new_create_time) - parse_utc(old_time)
            for ii in ["StartTime", "EndTime","ReportTime"]:
                if ii in i[n_step] and i[n_step][ii]:
                    new_start_time = parse_utc(i[n_step][ii]) + delta
                    i[n_step][ii] = new_start_time.strftime(FMT)
        self.insert_idmefv2(i[n_step])
        return response.PrewikkaResponse({})
