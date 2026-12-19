"""Builds Grab.shortcut (unsigned). Sign on a Mac with:
   shortcuts sign --mode anyone --input build/Grab-unsigned.shortcut --output Grab.shortcut
"""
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
def A(i, p): return {"WFWorkflowActionIdentifier": i, "WFWorkflowActionParameters": p}
def txt(s): return {"Value": {"string": s}, "WFSerializationType": "WFTextTokenString"}
EXT = {"Type": "ExtensionInput"}
EXT_TEXT = {"Type": "ExtensionInput", "Aggrandizements": [
    {"Type": "WFCoercionVariableAggrandizement", "CoercionItemClass": "WFStringContentItem"}]}

def if_contains(g, needle):
    return A("is.workflow.actions.conditional", {"GroupingIdentifier": g, "WFControlFlowMode": 0, "WFCondition": 99,
        "WFConditionalActionString": needle, "WFInput": {"Type": "Variable", "Variable": att(EXT_TEXT)}})
def end(g): return A("is.workflow.actions.conditional", {"GroupingIdentifier": g, "WFControlFlowMode": 2, "UUID": u()})
def get_file(uid):
    return A("AsheKube.app.a-Shell.GetFileIntent", {"UUID": uid, "ShowWhenRun": False,
        "fileName": ts([EXT]), "errorIfNotFound": True, "copyFile": True})
def notify(body):
    return A("is.workflow.actions.notification", {"WFNotificationActionTitle": "Grab",
        "WFNotificationActionBody": body, "WFNotificationActionSound": True})
EXIT = A("is.workflow.actions.exit", {})
def back_to_source():
    """Read the original link (via a-Shell Get File) and open it, returning to the same post."""
    f, t = u(), u()
    return [A("AsheKube.app.a-Shell.GetFileIntent", {"UUID": f, "ShowWhenRun": False,
                "fileName": "grab/source.txt", "errorIfNotFound": False, "copyFile": True}),
            A("is.workflow.actions.detect.text", {"UUID": t, "WFInput": att(out(f, "File"))}),
            A("is.workflow.actions.openurl", {"WFInput": att(out(t, "Text")), "ShowWhenRun": False})]

G = {k: u() for k in "photos files err".split()}
I = {k: u() for k in "fp ff link first b64 dict choose mode cmd".split()}
MENU = [("\U0001F3AC Video \u2014 Best Quality", "best"),
        ("\U0001F3B5 Audio Only", "audio"),
        ("\U0001F5A5\uFE0F Video \u2014 Max Resolution (4K)", "max")]
CMD_URL = "https://raw.githubusercontent.com/Tomashiyahu/Grab/main/grab.py"

acts = [
 A("is.workflow.actions.comment", {"WFCommentActionText":
   "Grab \u2014 download a video or its audio from the Share button.\n"
   "Needs the free a-Shell app (full version). The downloader (grab.py) is loaded from "
   "github.com/Tomashiyahu/Grab on every run. When the download ends, a-Shell runs this "
   "shortcut again with the file path, and the part below saves it."}),
 # --- phase 2: called back by a-Shell with the result ---
 if_contains(G["photos"], "grab/photos/"),
 get_file(I["fp"]),
 A("is.workflow.actions.savetocameraroll", {"WFInput": att(out(I["fp"], "File"))}),
 notify("\u2705 Saved to Photos"),
 *back_to_source(),
 EXIT,
 end(G["photos"]),
 if_contains(G["files"], "grab/files/"),
 get_file(I["ff"]),
 A("is.workflow.actions.documentpicker.save", {"WFInput": att(out(I["ff"], "File")), "WFAskWhereToSave": True}),
 notify("\u2705 Saved"),
 *back_to_source(),
 EXIT,
 end(G["files"]),
 if_contains(G["err"], "GRAB-ERROR"),
 A("is.workflow.actions.alert", {"WFAlertActionTitle": "Grab \u2014 download failed", "WFAlertActionCancelButtonShown": False,
   "WFAlertActionMessage": ts([EXT, "\n\nMake sure the post is public and try again."])}),
 EXIT,
 end(G["err"]),
 # --- phase 1: a link was shared ---
 A("is.workflow.actions.base64encode", {"UUID": I["b64"], "WFEncodeMode": "Encode",
   "WFBase64LineBreakMode": "None", "WFInput": att(EXT_TEXT)}),
 A("is.workflow.actions.dictionary", {"UUID": I["dict"], "WFItems": {"Value": {"WFDictionaryFieldValueItems": [
   {"WFItemType": 0, "WFKey": txt(k), "WFValue": txt(v)} for k, v in MENU]}, "WFSerializationType": "WFDictionaryFieldValue"}}),
 A("is.workflow.actions.choosefromlist", {"UUID": I["choose"], "WFChooseFromListActionPrompt": "Grab",
   "WFInput": att({**out(I["dict"], "Dictionary"), "Aggrandizements": [{"Type": "WFPropertyVariableAggrandizement", "PropertyName": "Keys"}]})}),
 A("is.workflow.actions.getvalueforkey", {"UUID": I["mode"], "WFInput": att(out(I["dict"], "Dictionary")),
   "WFDictionaryKey": ts([out(I["choose"], "Selected Item")])}),
 A("is.workflow.actions.gettext", {"UUID": I["cmd"], "WFTextActionText": ts([
   "curl -fsSL " + CMD_URL + " -o grab.py\n",
   "python3 grab.py ", out(I["mode"], "Dictionary Value"), " '", out(I["b64"], "Base64 Encoded"), "'"])}),
 A("AsheKube.app.a-Shell.ExecuteCommandIntent", {"ShowWhenRun": False, "keepGoing": True,
   "openWindow": "open", "command": att(out(I["cmd"], "Text"))}),
]
wf = {"WFWorkflowClientVersion": "4407", "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
 "WFWorkflowHasOutputFallback": False, "WFWorkflowHasShortcutInputVariables": True,
 "WFWorkflowIcon": {"WFWorkflowIconGlyphNumber": 61440, "WFWorkflowIconStartColor": 4282601983},
 "WFWorkflowImportQuestions": [], "WFQuickActionSurfaces": [],
 "WFWorkflowInputContentItemClasses": ["WFURLContentItem", "WFStringContentItem"],
 "WFWorkflowOutputContentItemClasses": [],
 "WFWorkflowNoInputBehavior": {"Name": "WFWorkflowNoInputBehaviorGetClipboard", "Parameters": {}},
 "WFWorkflowTypes": ["ActionExtension", "WFWorkflowTypeShowInSearch"], "WFWorkflowActions": acts}
os.makedirs("build", exist_ok=True)
p = "build/Grab-unsigned.shortcut"
plistlib.dump(wf, open(p, "wb"), fmt=plistlib.FMT_BINARY)
print(p, os.path.getsize(p), len(acts))
