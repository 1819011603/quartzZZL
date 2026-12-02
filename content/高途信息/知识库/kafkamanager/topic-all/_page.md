# Kafka Manager 消费组直链与分区积压查询

## 查集群和消费组

1. 在已登录的 Chrome 打开[全部 Topic](https://kafkamanager.baijia.com/kafka/topic/topic-all)，输入完整 Topic 名称并回车。逐行核对集群名称。Topic 链接中的 `clusterId` 就是该行的集群 ID。
2. 同样可以在页面的 DevTools 中调用 `GET /api/v1/normal/topics?dataCenter=cn`。在返回的 `data` 数组中按 `topicName` 精确匹配，再按 `clusterName` 选择环境并取出 `clusterId`。以下代码在已登录的 Kafka Manager 页面 Console 中运行。

```js
const topic = "gaotu.student_detail";
const region = "cn";
const response = await fetch("/api/v1/normal/topics?dataCenter=" + encodeURIComponent(region), {
  headers: {"X-Data-Center": region, "X_Project_Type": "open"}
});
const {data} = await response.json();
console.table(data.filter(row => row.topicName === topic)
  .map(({clusterId, clusterName, topicName}) => ({clusterId, clusterName, topicName})));
```

3. 打开选定集群的 Topic 详情，进入“消费组信息”，选取完整消费组名。对国内 broker 消费组，可用以下模板生成直链。变量值用 URL 查询参数编码。

```text
https://kafkamanager.baijia.com/kafka/topic/topic-detail?clusterId={clusterId}&topic={topicName}&consumerGroup={consumerGroup}&location=broker&region=cn#4
```

## 已验证实例

2026-12-02 在 Chrome DevTools 查到同名 Topic `gaotu.student_detail` 的两行：生产 `new-databus-prod` 为 **9**，测试 `new-dbus-test` 为 **31**。生产消费组为 `student-mdm-prod-gaotu.student_detail`。[打开生产消费组详情](https://kafkamanager.baijia.com/kafka/topic/topic-detail?clusterId=9&topic=gaotu.student_detail&consumerGroup=student-mdm-prod-gaotu.student_detail&location=broker&region=cn#4)

打开直链后核对页面展示的消费组、Partition ID、Consume Offset、Partition Offset 和 Lag。分区积压等于 Partition Offset 减 Consume Offset。DevTools Network 已验证该页请求返回 HTTP 200：

```text
GET /api/v1/normal/{clusterId}/consumers/{consumerGroup}/topics/{topic}/consume-details?location=broker&dataCenter=cn
```

## 从消费组列表打开 Grafana

打开 [Topic 消费组列表](https://kafkamanager.baijia.com/kafka/topic/topic-detail?clusterId=9&topic=gaotu.student_detail&region=cn#4)，找到目标组，点击该行右侧「Grafana监控」。打开的是 Topic 维度看板，链接携带集群和 Topic；在 Lag by Consumer Group 和 Message consume per minute 面板按完整组名识别曲线，与 Message in per minute 对照。复盘时将时间范围切到故障窗口。[本案 Grafana 看板](https://sre-grafana.baijia.com/d/VjSm9atIz/bigdata-kafka-exporter-overview?orgId=23&refresh=30s&var-job=databus-prod&var-instance=10.244.0.61:9313&var-topic=gaotu.student_detail)

判断是否重试：按同组、分区、同一批首 offset 和行 ID 对齐消费日志，再核对处理器异常和后续位点。Lag 曲线用于定位窗口；失败次数与重试原因需以应用日志核实。
