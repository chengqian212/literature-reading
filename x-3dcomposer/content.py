"""Independently written bilingual explanations, not reproduced paper prose.
Each tuple is (English explanation, Chinese translation, paragraph takeaway).
"""
SECTIONS = [
('overview','研究问题与阅读地图','Abstract; §1',[
('Start with a room photograph, masks identifying its objects, and a separate 3D asset for each object. The task is to arrange those assets so that they explain the photograph. X-3DComposer predicts placement jointly while leaving the supplied meshes intact.', '从一张房间照片、标出各物体的掩码，以及每个物体对应的独立三维资产出发，任务是把这些资产摆放成能够解释照片的场景。X-3DComposer 联合预测物体布局，并保留输入网格。','把“拿到物体模型”和“摆好模型”分开解决。'),
('Its central reformulation connects object placement to camera estimation. A rendered asset has a camera known in asset coordinates; the network predicts that camera in scene coordinates. Relating these descriptions recovers the asset transformation.', '核心改写是把物体摆放连接到相机估计：资产渲染图的相机在资产坐标系中已知，网络再预测它在场景坐标系中的描述，联系这两种描述即可恢复资产变换。','先预测渲染相机，再读取物体位姿。'),
('Read the architecture and coordinate diagram first, then the fixed-mesh comparisons, and finally the appendix protocols. The experiments support a reusable layout component, while dependence on masks, training distribution, and coordinate alignment limits broader conclusions.', '建议先读架构与坐标系示意图，再看固定网格的对照实验，最后核对附录协议。实验支持一种可复用的布局模块，但掩码依赖、训练分布和评测对齐限制了结论的外推。','按机制、证据、边界的顺序阅读。')],['S1.F1']),
('introduction','1 · 为什么需要独立布局模型','§1',[
('A strong asset generator can still produce an incorrect scene if its objects overlap, face the wrong direction, or have inconsistent proportions. Separating placement allows generated meshes and retrieved CAD models to share a common composition stage.', '即使资产生成器很强，如果物体相互穿插、朝向错误或比例不协调，场景仍然不正确。拆出布局阶段，就能让生成网格与检索得到的 CAD 模型共用一种场景组合模块。','资产质量与布局质量是两个问题。'),
('The advertised flexibility has a concrete interface: one or more scene images, object masks, and an asset associated with each target instance. It does not mean that segmentation, retrieval, or asset creation happens automatically inside this model.', '所谓灵活性有明确接口：一张或多张场景图、物体掩码，以及与各目标实例对应的资产。这并不表示模型内部自动完成了分割、检索或资产创建。','先准备好实例对应关系与资产。')],[]),
('related','2 · 与已有路线的关系','§2',[
('Coupled scene generators produce both geometry and placement. Stand-alone systems instead align supplied assets, sometimes through sampling, dense correspondence, or iterative refinement. The relevant distinction is which part of the pipeline is reusable when the asset source changes.', '耦合式场景生成方法同时输出几何与布局；独立布局系统则对齐已有资产，可能依赖采样、稠密对应或反复优化。比较这些路线时，应关注更换资产来源后，流程的哪一部分仍可复用。','独立布局模块的价值在于跨资产来源复用。'),
('Object pose systems often assume a CAD model with known physical dimensions and estimate one object at a time. Here, all instances participate in the same prediction, with three additional scale variables per object to accommodate differences in proportions.', '物体位姿系统常假设 CAD 模型物理尺寸已知，并逐个估计物体。本方法让所有实例参与同一次预测，并为每个物体增加三个尺度变量，以适应比例差异。','联合估计与逐轴尺度是任务范围的重要变化。'),
('VGGT-Ω supplies pretrained reasoning across images. Asset renders turn the placement problem into an image-based interface compatible with that backbone; this avoids learning an entirely new geometry encoder for arbitrary input meshes.', 'VGGT-Ω 提供预训练的跨图像推理能力。资产渲染把布局问题转成与该骨干兼容的图像接口，从而避免为任意输入网格重新训练完整几何编码器。','通过渲染复用多视图预训练能力。')],[]),
('problem','3.1 · 输入、输出与坐标系','§3.1; Eqs. 1–2',[
('Each object receives a rotation R, a translation t, and a positive three-axis scale s. For an asset point p, placement is x = R diag(s) p + t. Scale acts in asset axes before rotation; reversing that order generally changes the result.', '每个物体的输出包括旋转 R、平移 t 和三个轴向的正尺度 s。资产点 p 的摆放规则为 x = R diag(s) p + t。尺度先作用于资产坐标轴，再旋转；通常不能随意交换这两个操作。','九自由度 = 三维旋转、三维平移、三个轴向尺度。'),
('Before processing, each asset is centered by its bounding box and uniformly resized so that its longest box dimension becomes one. Scene outputs use the first scene camera as their reference, making the first input view operationally significant.', '处理前，每个资产按包围盒中心居中，并做统一缩放，使包围盒最长边为 1。场景输出以第一张场景图的相机为参考，因此第一视图的选择会影响实际结果。','资产归一化；场景坐标系由第一视图确定。'),
('Camera intrinsics K, relative camera poses P, and depth D can provide additional information. Intrinsics alone do not determine metric size. Depth or a camera trajectory with nonzero baseline can fix a length unit; otherwise output remains in normalized units.', '相机内参 K、相对相机位姿 P 和深度 D 可以补充几何信息。仅有内参不能确定真实尺寸；深度或具有非零基线的相机轨迹可以确定长度单位，否则输出仍使用归一化单位。','可选条件与真实尺度可辨识性需要分开理解。')],[]),
('views','3.2 · 把物体当作视图','§3.2',[
('The model processes three image groups: complete scene views for context, high-resolution object crops for detail, and renders showing each asset from known viewpoints. Crops compensate for small objects becoming indistinct when a whole scene is resized.', '模型处理三组图像：提供上下文的完整场景图、补充细节的高分辨率物体裁剪图，以及从已知视点得到的资产渲染图。裁剪图用于缓解整幅场景缩小后小物体细节丢失的问题。','场景图看关系，裁剪图看细节，渲染图连接资产。'),
('All groups enter the same image-processing backbone. The network predicts cameras for them, but the final object transformation is computed from asset-render predictions. Crop camera and depth outputs serve auxiliary training roles rather than a separate pose solver.', '三组图像进入同一个图像骨干，网络为其预测相机；最终物体变换由资产渲染图的预测结果计算。裁剪图的相机和深度输出承担辅助训练作用，并不是另一套最终位姿求解器。','区分网络辅助输出与最终布局读取路径。')],['S2.F2']),
('readout','3.2 · 位姿如何从相机读出','§3.2; Eqs. 3–4',[
('Let L denote a render camera in asset coordinates. Once the asset is scaled, the convention keeps the camera orientation and scales its center, yielding V. The predicted scene-frame camera P̂ and V then give a candidate rigid placement T = P̂ V⁻¹.', '设 L 是资产坐标系中的渲染相机。资产缩放后，论文采用保留相机方向、缩放相机中心的约定，得到 V。预测的场景相机 P̂ 与 V 随后给出候选刚体摆放 T = P̂ V⁻¹。','同一渲染相机的两套坐标描述给出物体变换。'),
('In expanded form, R = P̂ᴿ (Lᴿ)ᵀ and t = P̂ᵒ − R diag(s)Lᵒ. For anisotropic scaling, the camera construction is a shared convention of the labels and readout, rather than an exact general equivalence between perspective images under arbitrary stretching.', '展开后，R = P̂ᴿ (Lᴿ)ᵀ，t = P̂ᵒ − R diag(s)Lᵒ。对于非均匀缩放，这种相机构造是训练标签和读取步骤共用的约定，不应理解为任意拉伸下透视成像都严格等价。','闭式读取依赖模型采用的相机与尺度约定。'),
('Predicted log-scales are averaged and exponentiated before candidate poses are formed. Candidate translations are averaged, while averaged rotation matrices are projected back to valid rotations by SVD. This fusion requires no iterative pose optimization at inference.', '先平均预测的对数尺度并取指数，再计算各渲染视图对应的候选位姿。平移直接平均；旋转矩阵平均后用奇异值分解投影回合法旋转空间。这一融合步骤在推理时不需要迭代优化位姿。','先统一尺度，再融合多个渲染视角的位姿。')],['S3.F3']),
('network','3.3 · 网络、身份嵌入与条件编码','§3.3; Eq. 5',[
('Most pretrained weights stay frozen. Training updates the camera output branch, rank-32 LoRA adapters in attention, and the added identity and condition modules. Three log-scale outputs extend the camera head for render views.', '大部分预训练权重保持冻结。训练更新相机输出分支、注意力中的 rank-32 LoRA 适配器，以及新加入的身份和条件模块；相机头另增加三个用于渲染视图的对数尺度输出。','以少量适配模块保留骨干已有能力。'),
('Identity embeddings act like temporary instance labels. An object’s embedding appears in its masked scene regions, crops, and renders. Patch contributions are weighted by mask overlap, so repeated chairs can retain separate identities even when their appearances coincide.', '身份嵌入相当于临时实例标签。同一物体在场景掩码区域、裁剪图和渲染图中使用相同嵌入；图像块的贡献按掩码覆盖率加权，因此即使两把椅子外观相同，也能保持不同实例身份。','身份嵌入连接的是实例，不是语义类别。'),
('Camera information is encoded into camera tokens and image rays; depth has its own spatial encoder. Known render cameras are supplied in asset coordinates. Missing conditions are handled explicitly, rather than requiring every input to have a complete calibration.', '相机信息通过相机 token 与图像射线编码，深度则使用独立空间编码器。已知渲染相机以资产坐标表示；缺失条件被显式处理，因此不是每个输入都必须具备完整标定。','可选输入需要训练过的缺失条件机制。')],[]),
('training','3.4 · 监督信号与物理约束','§3.4; Eq. 6; Appendix A',[
('Training supervises scene geometry, render cameras, log-scales, and derived object poses. It also checks agreement between per-render pose candidates and the fused pose. Direct pose losses address errors that camera supervision alone might leave after readout.', '训练同时监督场景几何、渲染相机、对数尺度和读出的物体位姿，并约束各渲染候选与融合位姿一致。直接位姿损失用于补足仅监督相机却未必保证读取结果正确的问题。','训练目标覆盖相机预测到最终布局的完整链条。'),
('Symmetric assets admit multiple equivalent rotations, so supervision selects a compatible label. A training-only grounding head associates object views with their scene regions. Penetration and floor terms discourage inter-object overlap and unsupported vertical offsets.', '对称资产可能有多个等价旋转，因此监督会选择与预测相容的标签。仅训练时使用的 grounding 头把物体视图关联到场景区域；穿透与地面损失则抑制物体相互穿插，以及应落地物体的高度偏差。','对称性、区域对应与物理合理性分别约束不同错误。'),
('Sampling varies the number of scene views, target objects, asset renders, and available geometric conditions. Repeated instances are oversampled, and similar same-category assets sometimes replace originals. These choices teach instance association and tolerance to imperfect assets.', '采样会改变场景视图数、目标物体数、资产渲染数及可用几何条件；训练还提高重复实例场景的采样频率，并用同类别近似资产随机替换原资产。这些设计用于学习实例对应和容忍资产不完全匹配。','输入灵活性来自训练中的组合采样与替换增强。')],[]),
('protocol','4.1 · 测试集、指标与公平比较','§4.1; Appendix C',[
('IndoorMix combines held-out scenes from six indoor datasets; the separate 3D-FUTURE benchmark supplies rendered single-view scenes. IndoorMix contains 400 single-view and 224 multi-view scenes, but individual comparisons use the subset where all compared methods return every target pose.', 'IndoorMix 汇集六个室内数据集的留出场景，另用 3D-FUTURE 测试集评估渲染单视图场景。IndoorMix 有 400 个单视图和 224 个多视图场景，但各项对比使用所有参评方法都能输出全部目标位姿的共同子集。','测试集规模不等于每张结果表的实际样本量。'),
('Generated-asset evaluation normalizes and rigidly registers whole scenes before scoring. It chiefly measures relative arrangement. Ground-truth-CAD comparisons preserve camera-frame orientation and translation, with scale alignment only. Their metric values therefore answer different questions.', '生成资产评测先对整场景归一化并做刚体配准，主要衡量物体之间的相对布局。真实 CAD 对比保留相机坐标下的方向和平移，只做尺度对齐。因此两种协议的指标值回答的是不同问题。','不能跨不同对齐协议直接比较数字。'),
('CD-S is a squared point-distance measure averaged by scene; F-S assesses surface agreement; IoU-B compares corresponding axis-aligned object boxes. Reported Chamfer values are multiplied by 1000, and F-scores are percentages. All mask-consuming methods receive ground-truth masks.', 'CD-S 是按场景平均的平方点距离，F-S 衡量表面匹配程度，IoU-B 比较对应物体的轴对齐包围盒。表中 Chamfer 值乘以 1000，F-score 用百分数表示。所有需要掩码的方法都获得真实掩码。','先看单位、对齐方法和掩码来源，再读排名。')],[]),
('generated','4.2 · 固定网格，只替换布局','§4.2; Table 1',[
('Each generator supplies one fixed set of meshes. Its own layout, SceneMaker’s public pose component, and X-3DComposer then place that same set. Keeping geometry fixed isolates placement differences more effectively than comparing unrelated complete generation pipelines.', '每个生成器提供一组固定网格，再分别用其原生布局、SceneMaker 公开位姿模块和 X-3DComposer 摆放这组网格。固定几何比直接比较完全不同的生成流程更能隔离布局差异。','表 1 的关键控制变量是同一组网格。'),
('The reported average CD-S reduction against SceneMaker is about 52% on IndoorMix and 28% on 3D-FUTURE across four single-view mesh groups. This is a relative reduction in one metric, not a percentage-point increase in overall reconstruction success.', '在四组单视图网格结果上，相比 SceneMaker，论文报告 IndoorMix 的平均 CD-S 降低约 52%，3D-FUTURE 降低约 28%。这是一个指标的相对下降，不是整体重建成功率提高了相应百分点。','52% 与 28% 必须连同指标和分组一起理解。'),
('The improvement is broad but not universal: native FIRE3D has an F-S advantage of 0.08 points on 3D-FUTURE. Multi-view MV-SAM3D meshes show CD-S falling from 6.38 to 1.61 when placement is replaced. Visual examples are shown after registration.', '提升覆盖面较广，但并非每个指标都赢：3D-FUTURE 上 FIRE3D 原生布局的 F-S 高出 0.08 个百分点。多视图 MV-SAM3D 网格替换布局后，CD-S 从 6.38 降至 1.61。图示结果展示前也经过配准。','保留例外，且不要把配准后图示当成绝对相机定位证据。')],['S3.T1','S3.F4']),
('cad','4.3 · 已知真实尺寸 CAD 的位姿比较','§4.3; Table 2',[
('This comparison gives every method the correct CAD model at its physical size. X-3DComposer uses that size instead of its predicted scale in the final layout. It therefore evaluates pose estimation under known geometry, not the full difficulty of mismatched generated assets.', '该对比向所有方法提供正确 CAD 模型及其物理尺寸；X-3DComposer 在最终布局中用给定尺寸替代预测尺度。因此它衡量的是已知几何时的位姿估计，而不是近似生成资产带来的完整难度。','真实尺寸 CAD 实验与自由尺度资产实验应分开。'),
('Estimated conditions can be harmful: the multi-view CD-S changes from 0.85 without conditions to 75.95 with estimated K+P+D. Supplying ground-truth K+P+D yields 0.52. The useful lesson is that uncertain calibration should not automatically be treated as reliable input.', '估计条件可能有害：多视图 CD-S 从无条件时的 0.85，变为使用估计 K+P+D 时的 75.95；提供真实 K+P+D 则为 0.52。实际启示是，不能自动把不确定的标定当作可靠输入。','条件更多不等于精度更高，条件质量很关键。'),
('FoundationPose retains advantages on some box-overlap results when accurate depth is available. The paper’s evidence supports complementary strengths, rather than a claim that feed-forward prediction dominates iterative refinement under every input quality and metric.', '在深度准确时，FoundationPose 在部分包围盒重叠结果上仍有优势。论文证据更适合解释为各有长处，而不能推成前馈预测在所有输入质量和指标下都优于迭代细化。','强基线的优势同样属于结果的一部分。')],['S4.T2','S4.F5']),
('panorama','4.4 · 全景输入','§4.4; Appendix C',[
('A panorama becomes six perspective images with known within-panorama geometry. This supplies multiple viewing directions, but all six cameras share one center; those rotations alone do not establish physical scale.', '一幅全景图被转为六幅透视图，其全景内部几何关系已知。这样提供了多个观察方向，但六个相机共享一个中心，仅靠这些旋转不能确定物理尺度。','多方向观看不等于具备多位置视差。'),
('For two panoramas, their relative pose is not provided. The paper therefore reports no-condition and intrinsics-only settings, rather than giving a partially known pose set. The first perspective view is selected using input masks so that it sees many objects.', '两幅全景之间的相对位姿未知，因此论文报告无条件和仅内参设置，而不输入部分已知的位姿集合。第一幅透视图依据输入掩码选择，使其能看到较多物体。','全景拆分、条件可用性和首视图选择共同影响结果。')],['S4.T3','A3.F9']),
('ablation','4.5 · 消融、错配资产与实例身份','§4.5; Table 4',[
('Removing identity embeddings raises single-view CD-S from 9.49 to 72.70; removing pretraining raises it to 128.84. These large changes support the importance of instance association and pretrained geometry, within the shortened 3D-FRONT ablation schedule.', '去掉身份嵌入，单视图 CD-S 从 9.49 升至 72.70；去掉预训练则升至 128.84。这些变化支持实例关联与预训练几何能力的重要性，但结论限定于缩短训练日程的 3D-FRONT 消融设置。','消融证明组件在给定训练协议中的作用。'),
('Physics losses create a trade-off: removing them slightly improves surface metrics while penetration rises from 7.88% to 10.10%. A geometric similarity score and collision quality are distinct objectives; one cannot stand in for the other.', '物理损失呈现权衡：移除后表面指标略好，但穿透率从 7.88% 升至 10.10%。几何相似度与碰撞质量是不同目标，不能只用其中一个代表另一个。','评判布局时同时看几何与物理指标。'),
('Changing an asset’s texture or substituting a similar shape probes tolerance to mismatches. Swapping identity embeddings for identical objects swaps their assignments. These are targeted demonstrations of association behavior, rather than exhaustive robustness certification.', '更换资产纹理或替换近似形状用于探查错配容忍度；对相同物体交换身份嵌入，会交换它们的对应关系。这些是有针对性的关联机制展示，并非穷尽性的鲁棒性验证。','图 6 用干预展示身份控制与资产适应。')],['S4.T4','S4.F6']),
('runtime','4.5 · 速度、显存与视图数量','§4.5; Tables 5, 9',[
('The headline runtime is 0.91 seconds per scene with 5.2 GB peak GPU memory in the reported comparison. This does not specify the wall time of a complete application including segmentation, asset generation, data transfer, and rendering.', '论文对比中的代表性速度为每场景 0.91 秒，峰值 GPU 显存为 5.2 GB。这个数字没有给出包含分割、资产生成、数据传输和渲染的完整应用端到端时间。','约一秒对应论文测量的布局推理设置。'),
('On a separate 81-scene study, increasing scene views from one to eight changes runtime from 0.47 to 0.65 seconds and CD-S from 4.93 to 0.95. Increasing renders from four to eight costs 0.54 to 0.90 seconds with smaller gains in F-S and IoU-B.', '在独立的 81 场景分析中，场景视图从一张增至八张，耗时从 0.47 增至 0.65 秒，CD-S 从 4.93 降至 0.95。每物体渲染从四张增至八张时，耗时从 0.54 增至 0.90 秒，而 F-S 与 IoU-B 的收益较小。','场景视图与资产渲染视图带来的收益和成本不同。')],['S4.T5','A3.T9']),
('implementation','附录 A · 实现与训练细节','Appendix A; Eqs. 7–14',[
('The 1B backbone uses 1024-wide tokens and alternating frame/global attention blocks. Scene images contain roughly 416² pixels. The implementation has 64 learned identity vectors, giving a maximum of 64 objects per forward pass; training examples usually contain fewer.', '约 10 亿参数的骨干使用 1024 维 token，并交替执行帧内与全局注意力。场景图约有 416² 个像素。实现提供 64 个可学习身份向量，因此一次前向最多处理 64 个物体；训练样本通常包含更少物体。','“任意资源与视角”仍受实现容量约束。'),
('The appendix distinguishes the indoor model used for the main tables from the final model continued on generic objects. The latter changes crop sampling, render counts, and the per-GPU token budget. Its settings must not be silently assigned to every main-paper result.', '附录区分主表所用室内模型与继续加入通用物体训练得到的最终模型。后者的裁剪采样、渲染数量和每 GPU token 预算有所变化，不能把这些配置无差别套到所有正文实验。','复现时先对应模型版本，再对应超参数。'),
('Optimization uses AdamW, rank-32 LoRA, gradient clipping, warmup, and cosine learning-rate decay, with about 200k steps on eight GPUs. Scale, shape ratio, pose agreement, grounding, and physics all contribute to training; small visible objects receive higher scale-loss weight.', '优化使用 AdamW、rank-32 LoRA、梯度裁剪、预热和余弦学习率衰减，在八张 GPU 上训练约 20 万步。尺度、形状比例、位姿一致性、区域对应和物理约束共同参与训练；可见面积较小的物体获得更高尺度损失权重。','训练不是单一相机回归损失。')],[]),
('data','附录 B · 训练数据与资产替换','Appendix B; Table 6',[
('Training unifies synthetic indoor scenes, scanned scenes with aligned CAD annotations, and single-view images. Assets are pre-rendered from 32 viewpoints. This is the asset-view preparation pool, distinct from the four renders normally selected per object at main-paper inference.', '训练统一使用合成室内场景、带 CAD 对齐标注的扫描场景，以及单视图图像。每个资产预先从 32 个视点渲染；这是资产视图的准备池，不等于正文推理时通常为每个物体选用的四张渲染图。','离线准备数量与一次推理输入数量不同。'),
('A nearest-shape asset from the same category can replace an original with probability 0.5 when a substitute exists. Scan-aligned CAD models already include proportion mismatches, supplying additional supervision for nonuniform scaling.', '若存在替代物，训练中以 0.5 的概率用同类别、形状最接近的资产替换原资产。扫描场景对齐的 CAD 模型本身也可能与真实物体比例不同，为非均匀尺度学习提供额外监督。','资产错配增强建立在可用类别和几何关系上。')],['A2.T6']),
('evaluation','附录 C · 评测协议与训练重叠','Appendix C; Eq. 15',[
('All six IndoorMix datasets are represented among this model’s training sources, although the evaluated scenes are held out. Several baselines have narrower training coverage. Scene-level separation therefore does not establish unseen-dataset or unseen-asset generalization.', 'IndoorMix 六个数据集都出现在本模型的训练来源中，尽管评测场景已留出；部分基线的训练覆盖更窄。因此场景级划分本身并不能证明对未见数据集或未见资产的泛化。','留出场景、留出数据域与留出资产是不同标准。'),
('The appendix documents baseline adjustments and fixes, including ICP/Kabsch and PoseGAM coordinate handling. Multi-view single-object baselines estimate in a selected view and transfer to the first camera. Reproduction requires these exact interfaces and not just a list of model names.', '附录记录了基线调整与修复，包括 ICP/Kabsch 和 PoseGAM 坐标处理。单物体基线处理多视图时，在选定视图估计，再转换至第一相机。复现需要这些具体接口，而不只是模型名称清单。','协议实现会改变比较含义与数值。')],[]),
('additional','附录 D · 分数据集与补充可视化','Appendix D; Tables 7–8',[
('Per-dataset reporting shows both metrics best in 37 of 40 rows; the remaining exceptions occur in FIRE3D groups. Estimated intrinsics and depth have mixed effects. This breakdown prevents a favorable overall average from hiding all subgroup behavior.', '按数据集拆分后，40 行中有 37 行两个指标都最好，其余例外在 FIRE3D 组。估计内参与深度的影响并不一致。这种拆分有助于避免总体均值遮蔽子组表现。','总体提升需要用分组结果检查。'),
('Supplementary images provide camera views, overhead views, real scans, and panoramic cases. Overhead and novel views help expose depth and orientation errors that can remain hidden in a pleasing overlay from the input camera.', '补充图片提供相机视角、俯视图、真实扫描与全景案例。俯视和新视角有助于揭露深度及朝向错误，因为这些错误可能被输入相机中看似良好的叠加效果掩盖。','判断三维布局不能只看输入视角重投影。')],['A3.T7','A3.T8','A3.F7','A3.F8']),
('generic','附录 E · 通用物体扩展','Appendix E',[
('The final model adds generic-object training from BOP, simulated tabletops, and real images. Its HOPE illustrations contain held-out photos of objects already encountered during training, with 12–21 objects per photo. This supports instance-count transfer in those examples, not fully unseen-object performance.', '最终模型加入 BOP、模拟桌面和真实图像中的通用物体训练。HOPE 示例照片留出，但其中物体在训练中出现过，每张有 12–21 个物体。这支持所示案例中的实例数量迁移，并不是完全未见物体性能的证明。','通用物体扩展包含额外训练，且物体并非全新。'),
('The comparison supplies true-size models and ground-truth masks; the final model and FoundationPose also use sensor depth. The shown results are visually compared rather than accompanied by a complete quantitative generic-object benchmark table.', '对比提供真实尺寸模型和真实掩码，最终模型与 FoundationPose 还使用传感器深度。该部分展示视觉比较，没有配套完整的通用物体定量基准表。','定性相近不等同于定量全面胜出。')],['A3.F10']),
('limitations','附录 F · 失败案例与适用边界','Appendix F',[
('Mask quality is a central unresolved issue because experiments use ground-truth masks. Strong camera roll, sideways or inverted objects, small distant targets, and an unsuitable first reference view can also break the learned assumptions.', '由于实验使用真实掩码，预测掩码质量的影响仍未解决。大幅相机滚转、侧倒或倒置物体、远处小目标，以及不适合的第一参考视图，也可能破坏模型学习的假设。','输入分割与训练姿态分布会限制实际可用性。'),
('Incorrect intrinsics can produce floating distant objects. Physics terms reduce collisions without guaranteeing stable support or feasible layouts. A practical integration should examine novel views, collisions, and sensitivity to uncertain conditions before accepting a composed scene.', '错误内参可能导致远处物体悬浮。物理损失能减少碰撞，但不保证支撑稳定或布局可行。实际接入时，应在接受结果前检查新视角、碰撞情况，以及对不确定几何条件的敏感性。','几何预测需要独立检查，不能当作物理保证。')],['A3.F11']),
('takeaways','研究联系与使用建议','阅读者分析；非作者原文',[
('For an image-to-program project, the useful connection is modular: first generate an editable object asset, then use a separate placement component. X-3DComposer does not itself produce CAD programs, editable construction histories, or new asset geometry.', '对图像到程序的研究，可借鉴的是模块化连接：先生成可编辑物体资产，再用独立布局模块摆放。X-3DComposer 本身不生成 CAD 程序、可编辑建模历史或新的资产几何。','它更适合作为程序生成资产后的布局模块。'),
('A meaningful next evaluation would retain the same generated assets and vary masks, condition quality, and reference-view choice, measuring both relative arrangement and camera-frame placement. This is a proposed validation direction, not an experiment performed for this reader.', '有意义的后续评估可以固定同一批生成资产，改变掩码、几何条件质量和参考视图，同时测量相对布局与相机坐标定位。这是本阅读页提出的验证方向，并非已经完成的实验。','延续论文控制变量设计，检验实际输入中的误差。')],[]),
]

# Titles and original commentary. No original caption text is reproduced.
MEDIA = {
'S1.F1':('图 1 · 四种场景布局路线','introduction',[
('读图顺序','从 (a) 到 (d) 对照每条路线的输入、是否耦合资产生成、是否逐物体处理，以及是否需要迭代。重点是布局求解接口的变化。'),
('关键判断','(d) 展示一次处理全部实例的独立模块；资产来源可以变化，但资产与场景实例的对应仍需预先给定。'),
('证据边界','这是方法定位图，不是运行速度或泛化能力的定量证据。')]),
'S2.F2':('图 2 · 架构、符号与颜色图例','views',[
('左侧三路输入','最上面是完整场景，中间是高分辨率实例裁剪，下面是资产渲染。彩色边框把同一物体的裁剪与渲染连起来，不是物体材质颜色。'),
('中间计算路径','DINO 后交替执行帧内注意力与全局注意力。雪花表示冻结，火焰表示训练；LoRA 标记可学习适配器，而不是重新训练整个骨干。'),
('底部身份注入','身份向量通过线性投影进入注意力。帧内块注入 value；全局块还注入 query 与 key，用于跨图像绑定同一实例。'),
('右侧输出','Dense head 预测深度；相机头输出场景、裁剪与渲染相机。最终 9-DoF Layout 由渲染相机和对数尺度闭式读取，辅助裁剪输出不直接构成最终布局。')]),
'S3.F3':('图 3 · 三套相机坐标与闭式读取','readout',[
('上半图','蓝色是场景相机，紫色是裁剪相机，橙色是预测的资产渲染相机。它们都被表达在第一场景相机定义的共同坐标系中。'),
('下半图','左边 L 是原始资产坐标中的已知相机；乘尺度后得到 V；右边是同一相机在场景中的预测 P̂。利用这两套坐标恢复物体刚体变换。'),
('公式方向','按 T = P̂ V⁻¹ 理解：先从缩放资产坐标转换到相机局部，再由预测相机回到场景。必须保持 camera-to-reference 的位姿约定。'),
('非均匀尺度边界','相机中心逐轴缩放、方向保持不变属于论文的共同约定；不能直接推广成任意非均匀缩放后的严格透视等价。')]),
'S3.F4':('图 4 · 生成资产的布局比较','generated',[
('怎么看','沿同一行比较方法；同一组保留相同网格，只改变摆放。优先看遮挡边界、物体朝向、地面接触与相互距离。'),
('观察细节','合成室内与真实扫描同时出现，便于判断增益是否只来自干净渲染背景。查看新视角比单看输入视角更能发现深度错误。'),
('理解边界','展示前对整场景做了配准，因此主要支持相对布局改善，不直接证明原始相机坐标下的绝对位置正确。')]),
'S4.F5':('图 5 · 真实 CAD 的摆放结果','cad',[
('怎么看','虚线是真实目标位置；对照物体边缘、朝向与中心偏差。这里所有方法拿到真实尺寸 CAD。'),
('关键区别','网格误差被基本排除，比较集中在位姿和条件质量。不要把它与近似生成资产的全 9 自由度实验混为一谈。'),
('理解边界','图示代表性由作者选择；准确率和均值应回到表 2 的条件分组判断。')]),
'S4.F6':('图 6 · 纹理、形状替换与身份交换','ablation',[
('面板 a','同一资产更换纹理后检查摆放是否稳定，用于观察模型是否过度依赖外观纹理。'),
('面板 b','换成同类但不同形状资产，看尺度和摆放能否适应。此处的任意资产仍要求类别与形状具有合理关联。'),
('面板 c','两个外观相同实例交换身份嵌入后，对应资产交换，表明网络使用显式身份绑定，而非仅靠外观猜对应。'),
('图例','大图是输入，小图是预测，小插图显示资产。它是针对性机制演示，不是大规模错配强度扫描。')]),
'A3.F7':('图 7 · 更多生成资产场景','additional',[
('怎么看','逐数据域对照，再比较单视图和多视图组。真实扫描行与合成行的纹理、缺失表面与遮挡情况不同。'),
('标记解释','n/a 表示 SceneGen 未产生该场景结果，不能当作零误差。没有 CAD 标注的扫描物体，其目标参照可能是扫描网格片段。'),
('理解边界','图示中摆放所有可见物体与定量表的共同成功子集不是同一个取样概念，需分别核对。')]),
'A3.F8':('图 8 · 估计条件下的 CAD 结果','additional',[
('怎么看','单视图组配有相机视角和俯视图，多视图组侧重俯视对比；虚线标出真实位置。'),
('重点','输入视角中看起来对齐的物体，可能在俯视中仍存在明显深度偏差。特别观察沿观察方向被前后移动的物体。'),
('理解边界','这一图使用估计几何条件，不能与真实条件下的结果直接合并评价。')]),
'A3.F9':('图 9 · 一幅与两幅全景的结果','panorama',[
('面板 a','一幅全景的透视拆分可给出 K+P，叠加结果和斜视插图用于检查整体摆放；虚线是真实对象参照。'),
('面板 b','两幅全景提供不同采集位置，但相互位姿未知；所示模型设置使用 K。留意多位置观测对遮挡和深度的帮助。'),
('理解边界','一幅全景内部的多个视图共享相机中心，已知旋转关系不能恢复米制尺度。')]),
'A3.F10':('图 10 · HOPE 真实照片与通用物体','generic',[
('图例','每个物体在各方法列保持相同显示颜色；显示颜色用于跟踪实例，与输入照片原始纹理不同。'),
('条件核对','所有方法使用照片、内参、真实掩码和真实尺寸资产；FoundationPose 与最终模型另使用传感器深度。PoseGAM 不用深度。'),
('结论范围','最终模型接受过额外通用物体训练；照片留出但物体见过。这里是定性展示，不能据此宣布完整通用位姿基准上的定量领先。')]),
'A3.F11':('图 11 · 两类失败','limitations',[
('面板 a','第一视图没有目标物体，多视图又来自同一相机中心。缺少合适参考使预测物体旋转发生较大错误。'),
('面板 b','估计内参不准确时，远处物体可能浮空。输入条件与网络先验发生冲突，不能假设条件总带来帮助。'),
('对照方式','按输入、预测、真实及两者的新视角依次看；虚线标真实物体，重点是输入视角不明显而新视角暴露的误差。')]),
}
TABLE_NOTES = {
'S3.T1':('表 1 · 相同生成网格的布局结果','同一 Meshes 组共用几何，Native 是生成器原布局。CD 越低越好；F 与 IoU 越高越好。重点比较组内差异，且生成网格协议允许整场景 ICP。'),
'S4.T2':('表 2 · 真实尺寸 CAD 与条件质量','先区分估计条件和真实条件两大块，再比较单视图、多视图和数据集。估计 K+P+D 的多视图 CD-S 75.95 是重要反例；真实条件也不保证所有指标都赢。'),
'S4.T3':('表 3 · 全景输入比较','按一幅和两幅全景分组。K 是内参，P 是相机位姿；两幅全景之间没有已知位姿，因此有些格子不适用。'),
'S4.T4':('表 4 · 组件消融与穿透','这一表来自缩短日程的 3D-FRONT 设置。Pen. 是穿透超过 4 cm 的物体比例；删除物理损失后表面指标略好，但穿透率升高。'),
'S4.T5':('表 5 · 推理时间与显存','时间与显存是不同维度：X-3DComposer 0.91 s、5.2 GB，速度领先该表但显存并非最小。不能由此推出全流程一秒完成。'),
'A2.T6':('表 6 · 数据来源与采样份额','Scenes 是场景数，单视图来源按图像数统计；Share 是训练采样份额，而非简单按场景数计算的占比。'),
'A3.T7':('表 7 · 分数据集结果','读取每行实际 #Scenes，再看 F-S 和 IoU-B。共同成功子集使每组样本数可能不同；总体均值不能替代逐域分析。'),
'A3.T8':('表 8 · 无条件与估计 K+D','对照同一资产组内 none 和 K+D。指标改善方向并不完全一致，四舍五入后相同的数值不代表隐藏的显著差异。'),
'A3.T9':('表 9 · 场景视图数 S 与渲染数 M','左右分别改变 S 和 M，并固定另一个因素，样本为 81 场景。更多渲染的 CD-S 不严格单调；注意精度、时间与显存的权衡。'),
}
