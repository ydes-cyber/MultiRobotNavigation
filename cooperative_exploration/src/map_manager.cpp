#include <memory>
#include <string>

#include "nav_msgs/msg/occupancy_grid.hpp"
#include "rclcpp/rclcpp.hpp"

class MapManager : public rclcpp::Node
{
public:
  MapManager()
  : Node("map_manager")
  {
    // TODO: Declare active_robots, shared_frame, and each robot's map frame and start pose.
    // TODO: Create one /<robot>/map subscription per active robot and a /shared_map publisher.
    // TODO: Match the SLAM publishers' QoS and publish the configured static TF transforms.
  }

private:
  using Grid = nav_msgs::msg::OccupancyGrid;

  void receive_map(const std::string & /*robot_id*/, Grid::ConstSharedPtr /*map*/)
  {
    // TODO: Validate the frame, resolution, dimensions, and data size.
    // TODO: Cache the latest valid map for this robot.
    // TODO: Merge and publish once every active robot has a valid map.
  }

  void merge_maps()
  {
    // TODO: Combine each grid's origin pose with its robot's measured starting pose.
    // TODO: Choose shared grid bounds and resolution, then sample the aligned local grids.
    // TODO: Let occupied cells win free/occupied conflicts. Preserve known values over unknown.
  }

  void publish_shared_map()
  {
    // TODO: Set the shared frame and timestamp, then publish the fused occupancy grid.
  }
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<MapManager>());
  rclcpp::shutdown();
  return 0;
}
