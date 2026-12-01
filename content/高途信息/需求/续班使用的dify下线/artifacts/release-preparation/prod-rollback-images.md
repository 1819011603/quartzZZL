# 计划24636生产回滚镜像只读核实

Pod查询：2026-12-01T10:08:28.247962+08:00；部署配置查询：2026-12-01T10:08:41.905969+08:00。仅getServicePods(environment=prod)与listWorkDeploy只读请求，无发布、推理或配置修改。未读取gitCloneCmd或凭据。

|服务|namespace|当前实例数|镜像tag（回滚登记值）|交叉核对|
|---|---|---:|---|---|
|baijia.gaotu.Business.operation-workbench.student-data|prod|18|release-fa10d604-20261130231258|全部实例与mainImage一致|
|baijia.gaotu.Business.operation-workbench.student-data|prod-1|2|release-fa10d604-20261130231258|全部实例与mainImage一致|
|baijia.gaotu.Business.counseling-workbench.student-data-dws|prod|16|release-5ac13dfb-20261130215842|全部实例与mainImage一致|
|baijia.gaotu.Business.counseling-workbench.student-data-dws|prod-1|0|未返回部署项|两接口均未返回实例/部署项|
|baijia.gt.jiaoyan.ees-be.student-data-gps|prod|3|release-fa10d604-20261201091237|全部实例与mainImage一致|
|baijia.gt.jiaoyan.ees-be.student-data-gps|prod-1|0|未返回部署项|两接口均未返回实例/部署项|

student-data prod18实例均Running/UP，prod-1两实例Running且未返回Eureka字段；dws prod16实例Running/UP，gps prod3实例Running/UP。完整逐实例名称及镜像在JSON中，未用“最新一个Pod”代表所有实例。

仅student-data存在prod-1记录。dws/gps的prod-1两接口均成功返回空，不虚构回滚镜像，也不据此断言永远不存在该环境。接口返回镜像tag而非registry全路径；这些mainImage正是本地发布工具用于回滚登记的数据源，不拼造镜像仓库地址。

供d759ca登记：student-data prod/prod-1均release-fa10d604-20261130231258；dws prod为release-5ac13dfb-20261130215842；gps prod为release-fa10d604-20261201091237。三服务不可统一产物。实际生产变更前应重新回读，防准备期间已有其他发布；本轮没有修改计划24636，由主Worker转交对应任务登记。
