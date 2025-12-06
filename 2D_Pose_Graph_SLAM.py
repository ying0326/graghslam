import gtsam
import numpy as np


def main():
    # ---------- 1. 建立 factor graph ----------
    graph = gtsam.NonlinearFactorGraph()

    # 噪聲模型 (noise model)
    # Prior: x, y 誤差標準差 0.1 m，角度 5 deg
    prior_noise = gtsam.noiseModel.Diagonal.Sigmas(
        np.array([0.1, 0.1, np.deg2rad(5.0)])
    )

    # Odometry / loop closure: 誤差較小一點
    odo_noise = gtsam.noiseModel.Diagonal.Sigmas(
        np.array([0.2, 0.2, np.deg2rad(5.0)])
    )

    # ---------- 2. 建立節點的 Key ----------
    X = lambda i: gtsam.Symbol('x', i)

    # ---------- 3. Prior factor：固定起點 ----------
    prior_pose = gtsam.Pose2(0.0, 0.0, 0.0)  # (x, y, theta)
    print("DEBUG prior_pose =", prior_pose, "type =", type(prior_pose))
    graph.add(gtsam.PriorFactorPose2(X(0), prior_pose, prior_noise))

    # ---------- 4. Odometry factors ----------
    odometry = gtsam.Pose2(2.0, 0.0, 0.0)

    for i in range(4):
        graph.add(gtsam.BetweenFactorPose2(X(i), X(i + 1), odometry, odo_noise))

    # ---------- 5. Loop closure factor ----------
    loop_closure_meas = gtsam.Pose2(-6.1, 0.1, np.deg2rad(2.0))
    graph.add(
        gtsam.BetweenFactorPose2(
            X(1), X(4), loop_closure_meas, odo_noise
        )
    )

    # ---------- 6. 初始估計 initial guess ----------
    initial = gtsam.Values()
    initial.insert(X(0), gtsam.Pose2(0.0, 0.0, 0.0))

    initial.insert(X(1), gtsam.Pose2(2.1, -0.1, np.deg2rad(2.0)))
    initial.insert(X(2), gtsam.Pose2(4.1, 0.2, np.deg2rad(4.0)))
    initial.insert(X(3), gtsam.Pose2(6.2, -0.2, np.deg2rad(-3.0)))
    initial.insert(X(4), gtsam.Pose2(8.3, 0.3, np.deg2rad(5.0)))

    print("Initial estimate:")
    for i in range(5):
        print(f"  x{i} =", initial.atPose2(X(i)))

    # ---------- 7. 使用 Gauss-Newton 做非線性優化 ----------
    params = gtsam.GaussNewtonParams()
    params.setVerbosity("ERROR")
    optimizer = gtsam.GaussNewtonOptimizer(graph, initial, params)
    result = optimizer.optimize()

    print("\nOptimized result:")
    for i in range(5):
        print(f"  x{i} =", result.atPose2(X(i)))

    # ---------- 8. 計算最終誤差 ----------
    error_before = graph.error(initial)
    error_after = graph.error(result)
    print(f"\nTotal error before optimization: {error_before:.4f}")
    print(f"Total error after  optimization: {error_after:.4f}")


if __name__ == "__main__":
    main()
