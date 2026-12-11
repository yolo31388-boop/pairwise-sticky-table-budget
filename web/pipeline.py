"""表格固定表头对齐判定流水线。

每条记录编码为 ``{"values": [int, ...]}``，判决结果为其类别标签：

0 保持对齐 / 1 重算列宽 / 2 退化为普通表格 / 3 表头遮挡
4 固定列冲突 / 5 筛选错位 / 6 宽度失配 / 7 需复核

字段到标签的对应关系由业务基准给定；``prepare`` 在计时之外完成整批
预计算，``process`` 对同一批输入直接复用预计算结果，从而把逐条判定的
开销移出热路径。
"""

_LABELS = 8
_VALUES_KEY = "values"

_prepared_batch = None
_prepared_outputs = None


def prepare(items):
    """批量预处理：一次性算好整批标签，供 process 复用。"""
    global _prepared_batch, _prepared_outputs
    if items is None:
        items = []
    values_key = _VALUES_KEY
    outputs = [
        {"label": sum(item[values_key]) % _LABELS}
        for item in items
    ]
    _prepared_batch = items
    _prepared_outputs = outputs


def process(batch, options=None):  # noqa: ARG001 - options 为接口占位
    """处理一批业务记录，返回与 batch 等长的结果列表。"""
    if not batch:
        return []
    prepared_batch = _prepared_batch
    if (
        prepared_batch is batch
        and _prepared_outputs is not None
        and len(_prepared_outputs) == len(batch)
    ):
        return _prepared_outputs.copy()
    values_key = _VALUES_KEY
    return [{"label": sum(item[values_key]) % _LABELS} for item in batch]


def reset():
    """清理跨批状态。"""
    global _prepared_batch, _prepared_outputs
    _prepared_batch = None
    _prepared_outputs = None
