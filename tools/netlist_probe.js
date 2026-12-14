/**
 * 网表读取验证脚本
 *
 * 通过 easyeda-cli 在嘉立创 EDA 专业版会话中执行：
 *   lceda-pro invoke --session <session-id> --code-file tools/netlist_probe.js
 *
 * 前提：原理图图页必须已打开并激活，否则 getNetlist 返回空字符串。
 * 输出：器件的位号、引脚号、网络名、型号与 Datasheet 链接。
 */

(async () => {
  try {
    const projectReady = await eda.dmt_Project.waitForReady();
    if (!projectReady) {
      return { ok: false, error: 'PROJECT_NOT_READY' };
    }

    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    if (!pages || pages.length === 0) {
      return { ok: false, error: 'NO_SCHEMATIC_PAGE' };
    }

    const tabId = await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await eda.dmt_EditorControl.waitForDocumentReady(tabId);
    await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 });

    const raw = await eda.sch_Netlist.getNetlist('JLCEDA');
    if (!raw) {
      return { ok: false, error: 'EMPTY_NETLIST' };
    }

    const netlist = JSON.parse(raw);
    const components = netlist.components || {};
    const result = [];

    for (const key of Object.keys(components)) {
      const comp = components[key];
      const props = comp.props || {};
      const pins = [];

      for (const pinKey of Object.keys(comp.pinInfoMap || {})) {
        const pin = comp.pinInfoMap[pinKey];
        pins.push({
          number: pin.number,
          name: pin.name,
          net: pin.net
        });
      }

      result.push({
        designator: props.Designator,
        value: props.Value,
        manufacturerPart: props['Manufacturer Part'],
        datasheet: props.Datasheet,
        pins: pins
      });
    }

    return {
      ok: true,
      version: netlist.version,
      componentCount: result.length,
      components: result
    };
  } catch (error) {
    return {
      ok: false,
      error: String(error && error.message ? error.message : error)
    };
  }
})();
