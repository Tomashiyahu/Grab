import os, plistlib, uuid
OBJ = "\ufffc"
def u(): return str(uuid.uuid4()).upper()
def L(s): return len(s.encode("utf-16-le")) // 2
def ts(segs):
    t, a = "", {}
    for s in segs:
        if isinstance(s, str): t += s
        else: a["{%d, 1}" % L(t)] = s; t += OBJ
    v = {"string": t}
    if a: v["attachmentsByRange"] = a
    return {"Value": v, "WFSerializationType": "WFTextTokenString"}
def out(i, n): return {"OutputName": n, "OutputUUID": i, "Type": "ActionOutput"}
def att(v): return {"Value": v, "WFSerializationType": "WFTextTokenAttachment"}
def var(v): return {"Type": "Variable", "Variable": att(v)}
def A(i, p): return {"WFWorkflowActionIdentifier": i, "WFWorkflowActionParameters": p}
def txt(s): return {"Value": {"string": s}, "WFSerializationType": "WFTextTokenString"}
EXT = {"Type": "ExtensionInput"}
def ashell(cmd, window="close", uid=None):
    p = {"ShowWhenRun": False, "keepGoing": True, "openWindow": window, "command": cmd}
    if uid: p["UUID"] = uid
    return A("AsheKube.app.a-Shell.ExecuteCommandIntent", p)
def iff(g, v, cond, extra, uid=None):
    p = {"GroupingIdentifier": g, "WFControlFlowMode": 0, "WFCondition": cond, "WFInput": var(v)}
    p.update(extra)
    if uid: p["UUID"] = uid
    return A("is.workflow.actions.conditional", p)
def els(g): return A("is.workflow.actions.conditional", {"GroupingIdentifier": g, "WFControlFlowMode": 1})
def end(g): return A("is.workflow.actions.conditional", {"GroupingIdentifier": g, "WFControlFlowMode": 2, "UUID": u()})

script = open("grab.py", encoding="utf-8").read()
I = {k: u() for k in "script b64 dict choose mode clip dclip dshare first urlb64 cmd res restext split status kind path file".split()}
G = {k: u() for k in "input ok kind".split()}
VAR = "GrabLinks"
DICT = [("\U0001F3AC Video \u2014 Best Quality", "best"),
        ("\U0001F3B5 Audio Only", "audio"),
        ("\U0001F5A5\uFE0F Video \u2014 Max Resolution (4K, saves to Files)", "max")]

acts = [
 A("is.workflow.actions.comment", {"WFCommentActionText":
   "Grab \u2014 download videos or audio from YouTube, Instagram, Facebook and more.\n"
   "Requires the free a-Shell app (the full version, not a-Shell mini).\n"
   "Everything runs on your iPhone with yt-dlp. The Text block below is the downloader script."}),
 A("is.workflow.actions.gettext", {"UUID": I["script"], "WFTextActionText": script}),
 A("is.workflow.actions.base64encode", {"UUID": I["b64"], "WFEncodeMode": "Encode",
   "WFBase64LineBreakMode": "None", "WFInput": att(out(I["script"], "Text"))}),
 # link: shared input, otherwise clipboard
 iff(G["input"], EXT, 100, {}),
 A("is.workflow.actions.detect.link", {"UUID": I["dshare"], "WFInput": att(EXT)}),
 A("is.workflow.actions.setvariable", {"WFVariableName": VAR, "WFInput": att(out(I["dshare"], "URLs"))}),
 els(G["input"]),
 A("is.workflow.actions.getclipboard", {"UUID": I["clip"]}),
 A("is.workflow.actions.detect.link", {"UUID": I["dclip"], "WFInput": att(out(I["clip"], "Clipboard"))}),
 A("is.workflow.actions.setvariable", {"WFVariableName": VAR, "WFInput": att(out(I["dclip"], "URLs"))}),
 end(G["input"]),
 A("is.workflow.actions.getitemfromlist", {"UUID": I["first"], "WFItemSpecifier": "First Item",
   "WFInput": att({"Type": "Variable", "VariableName": VAR})}),
 A("is.workflow.actions.base64encode", {"UUID": I["urlb64"], "WFEncodeMode": "Encode",
   "WFBase64LineBreakMode": "None", "WFInput": att(out(I["first"], "Item from List"))}),
 # menu
 A("is.workflow.actions.dictionary", {"UUID": I["dict"], "WFItems": {"Value": {"WFDictionaryFieldValueItems": [
   {"WFItemType": 0, "WFKey": txt(k), "WFValue": txt(v)} for k, v in DICT]}, "WFSerializationType": "WFDictionaryFieldValue"}}),
 A("is.workflow.actions.choosefromlist", {"UUID": I["choose"], "WFChooseFromListActionPrompt": "What do you want to download?",
   "WFInput": att({**out(I["dict"], "Dictionary"), "Aggrandizements": [{"Type": "WFPropertyVariableAggrandizement", "PropertyName": "Keys"}]})}),
 A("is.workflow.actions.getvalueforkey", {"UUID": I["mode"], "WFInput": att(out(I["dict"], "Dictionary")),
   "WFDictionaryKey": ts([out(I["choose"], "Selected Item")])}),
 # run in a-Shell
 A("is.workflow.actions.gettext", {"UUID": I["cmd"], "WFTextActionText": ts([
   "mkdir -p grab\n",
   "python3 -c \"import base64,pathlib;pathlib.Path('grab/grab.py').write_bytes(base64.b64decode('",
   out(I["b64"], "Base64 Encoded"), "'))\"\n",
   "python3 grab/grab.py ", out(I["mode"], "Dictionary Value"), " '", out(I["urlb64"], "Base64 Encoded"), "'\n",
   "open shortcuts://"])}),
 ashell(att(out(I["cmd"], "Text")), "open"),
 A("is.workflow.actions.waittoreturn", {}),
 # read result
 A("AsheKube.app.a-Shell.GetFileIntent", {"UUID": I["res"], "ShowWhenRun": False, "fileName": "grab/result.txt",
   "errorIfNotFound": False, "copyFile": True}),
 A("is.workflow.actions.detect.text", {"UUID": I["restext"], "WFInput": att(out(I["res"], "File"))}),
 A("is.workflow.actions.text.split", {"UUID": I["split"], "text": att(out(I["restext"], "Text")), "WFTextSeparator": "New Lines"}),
 A("is.workflow.actions.getitemfromlist", {"UUID": I["status"], "WFItemSpecifier": "Item At Index", "WFItemIndex": 1,
   "WFInput": att(out(I["split"], "Split Text"))}),
 A("is.workflow.actions.getitemfromlist", {"UUID": I["kind"], "WFItemSpecifier": "Item At Index", "WFItemIndex": 2,
   "WFInput": att(out(I["split"], "Split Text"))}),
 iff(G["ok"], out(I["status"], "Item from List"), 4, {"WFConditionalActionString": "OK"}),
 A("is.workflow.actions.getitemfromlist", {"UUID": I["path"], "WFItemSpecifier": "Item At Index", "WFItemIndex": 3,
   "WFInput": att(out(I["split"], "Split Text"))}),
 A("AsheKube.app.a-Shell.GetFileIntent", {"UUID": I["file"], "ShowWhenRun": False,
   "fileName": ts([out(I["path"], "Item from List")]), "errorIfNotFound": True, "copyFile": True}),
 iff(G["kind"], out(I["kind"], "Item from List"), 4, {"WFConditionalActionString": "photos"}),
 A("is.workflow.actions.savetocameraroll", {"WFInput": att(out(I["file"], "File"))}),
 A("is.workflow.actions.notification", {"WFNotificationActionTitle": "Grab", "WFNotificationActionBody": "\u2705 Saved to Photos", "WFNotificationActionSound": True}),
 els(G["kind"]),
 A("is.workflow.actions.documentpicker.save", {"WFInput": att(out(I["file"], "File")), "WFAskWhereToSave": True}),
 A("is.workflow.actions.notification", {"WFNotificationActionTitle": "Grab", "WFNotificationActionBody": "\u2705 Saved to Files", "WFNotificationActionSound": True}),
 end(G["kind"]),
 els(G["ok"]),
 A("is.workflow.actions.alert", {"WFAlertActionTitle": "Grab \u2014 download failed", "WFAlertActionCancelButtonShown": False,
   "WFAlertActionMessage": ts([out(I["restext"], "Text"),
   "\n\nTips: make sure the post is public, check your internet, and try again. "
   "If it was the first run, open a-Shell once and wait for the install to finish."])}),
 end(G["ok"]),
 ashell("rm -rf grab"),
]
wf = {"WFWorkflowClientVersion": "4407", "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
 "WFWorkflowHasOutputFallback": False, "WFWorkflowHasShortcutInputVariables": True,
 "WFWorkflowIcon": {"WFWorkflowIconGlyphNumber": 61528, "WFWorkflowIconStartColor": 4282601983},
 "WFWorkflowImportQuestions": [], "WFQuickActionSurfaces": [],
 "WFWorkflowInputContentItemClasses": ["WFURLContentItem", "WFStringContentItem"],
 "WFWorkflowOutputContentItemClasses": [],
 "WFWorkflowNoInputBehavior": {"Name": "WFWorkflowNoInputBehaviorGetClipboard", "Parameters": {}},
 "WFWorkflowTypes": ["ActionExtension", "WFWorkflowTypeShowInSearch"], "WFWorkflowActions": acts}
os.makedirs("build", exist_ok=True)
p = "build/Grab-unsigned.shortcut"
plistlib.dump(wf, open(p, "wb"), fmt=plistlib.FMT_BINARY)
print(p, os.path.getsize(p), len(acts))
