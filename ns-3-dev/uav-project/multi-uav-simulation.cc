#include <iostream>
#include <cmath>
#include <vector>

#include "ns3/core-module.h"
#include "ns3/mobility-module.h"

using namespace ns3;

int main()
{
    // --------------------------------------------------
    // STEP 1: CREATE UAVs AND GROUND USERS
    // --------------------------------------------------

    NodeContainer uavs;
    uavs.Create(3);

    NodeContainer users;
    users.Create(30);

    // --------------------------------------------------
    // STEP 2: INSTALL MOBILITY MODEL
    // --------------------------------------------------

    MobilityHelper mobility;

    mobility.SetMobilityModel(
        "ns3::ConstantPositionMobilityModel");

    mobility.Install(uavs);
    mobility.Install(users);

    // --------------------------------------------------
    // STEP 3: INITIAL UAV POSITIONS
    // --------------------------------------------------

    Ptr<ConstantPositionMobilityModel> uavMobility[3];

    uavMobility[0] =
        uavs.Get(0)->GetObject<ConstantPositionMobilityModel>();

    uavMobility[1] =
        uavs.Get(1)->GetObject<ConstantPositionMobilityModel>();

    uavMobility[2] =
        uavs.Get(2)->GetObject<ConstantPositionMobilityModel>();

    uavMobility[0]->SetPosition(Vector(200, 200, 100));
    uavMobility[1]->SetPosition(Vector(500, 500, 100));
    uavMobility[2]->SetPosition(Vector(800, 800, 100));

    // --------------------------------------------------
    // STEP 4: GROUND USER POSITIONS
    // --------------------------------------------------

    Ptr<ConstantPositionMobilityModel> userMobility[30];

    for (int i = 0; i < 30; i++)
    {
        userMobility[i] =
            users.Get(i)->GetObject<ConstantPositionMobilityModel>();

        double x = 100 + i * 25;
        double y = 100 + i * 20;

        userMobility[i]->SetPosition(Vector(x, y, 0));
    }

    // --------------------------------------------------
    // STEP 5: DISPLAY INITIAL UAV POSITIONS
    // --------------------------------------------------

    std::cout << "\nInitial UAV Positions:\n";

    for (int i = 0; i < 3; i++)
    {
        Vector pos = uavMobility[i]->GetPosition();

        std::cout << "UAV " << i
                  << " : (" << pos.x
                  << ", " << pos.y
                  << ", " << pos.z << ")\n";
    }

    // --------------------------------------------------
    // STEP 6: DISPLAY GROUND USER POSITIONS
    // --------------------------------------------------

    std::cout << "\nGround User Positions:\n";

    for (int i = 0; i < 30; i++)
    {
        Vector pos = userMobility[i]->GetPosition();

        std::cout << "User " << i
                  << " : (" << pos.x
                  << ", " << pos.y
                  << ", " << pos.z << ")\n";
    }

    // --------------------------------------------------
    // STEP 7: DIVIDE USERS INTO 4 TRAFFIC ZONES
    // --------------------------------------------------

    int zoneCount[4] = {0, 0, 0, 0};

    std::vector<int> userZone(users.GetN(), -1);

    for (int i = 0; i < 30; i++)
    {
        Vector pos = userMobility[i]->GetPosition();

        int zone;

        if (pos.x < 500 && pos.y < 500)
        {
            zone = 0;
        }
        else if (pos.x >= 500 && pos.y < 500)
        {
            zone = 1;
        }
        else if (pos.x < 500 && pos.y >= 500)
        {
            zone = 2;
        }
        else
        {
            zone = 3;
        }

        zoneCount[zone]++;
        userZone[i] = zone;
    }

    std::cout << "\nUsers in Each Traffic Zone:\n";

    for (int z = 0; z < 4; z++)
    {
        std::cout << "Zone " << z + 1
                  << " : " << zoneCount[z]
                  << " users\n";
    }

    // --------------------------------------------------
    // STEP 8: TRAFFIC DEMAND GENERATION
    // --------------------------------------------------

    Ptr<UniformRandomVariable> traffic =
        CreateObject<UniformRandomVariable>();

    traffic->SetAttribute("Min", DoubleValue(10.0));
    traffic->SetAttribute("Max", DoubleValue(100.0));

    double zoneX[4] = {250, 750, 250, 750};
    double zoneY[4] = {250, 250, 750, 750};

    double zoneTrafficDemand[4] = {0, 0, 0, 0};

    std::cout << "\nDynamic Traffic Generation:\n";

    // --------------------------------------------------
    // STEP 9: TRAFFIC-AWARE UAV MOVEMENT
    // --------------------------------------------------

    for (int t = 0; t < 5; t++)
    {
        double demand[4];

        std::cout << "\nTime Step " << t + 1 << "\n";

        // Generate traffic for each zone

        for (int z = 0; z < 4; z++)
        {
            demand[z] = traffic->GetValue();

            zoneTrafficDemand[z] = demand[z];

            std::cout << "Zone " << z + 1
                      << " Demand: "
                      << demand[z] << " Mbps\n";
        }

        // Find the zone with maximum traffic

        int busiestZone = 0;

        for (int z = 1; z < 4; z++)
        {
            if (demand[z] > demand[busiestZone])
            {
                busiestZone = z;
            }
        }

        std::cout << "Busiest Zone: "
                  << busiestZone + 1 << "\n";

        // Move all UAVs towards the busiest zone

        for (int j = 0; j < 3; j++)
        {
            Vector currentPosition =
                uavMobility[j]->GetPosition();

            double dx = zoneX[busiestZone] - currentPosition.x;
            double dy = zoneY[busiestZone] - currentPosition.y;

            double distance = std::sqrt(dx * dx + dy * dy);

            double maxMovement = 30.0;

            if (distance > maxMovement)
            {
                dx = (dx / distance) * maxMovement;
                dy = (dy / distance) * maxMovement;
            }

            double newX = currentPosition.x + dx;
            double newY = currentPosition.y + dy;

            uavMobility[j]->SetPosition(
                Vector(newX, newY, currentPosition.z));

            std::cout << "UAV " << j
                      << " moved to ("
                      << newX << ", "
                      << newY << ", "
                      << currentPosition.z << ")\n";
        }
    }

    // --------------------------------------------------
    // STEP 10: USER ASSOCIATION WITH NEAREST UAV
    // --------------------------------------------------

    int uavUserCount[3] = {0, 0, 0};

    std::vector<int> userAssociatedUAV(users.GetN(), -1);

    std::cout << "\nUser Association:\n";

    for (int i = 0; i < 30; i++)
    {
        Vector userPosition =
            userMobility[i]->GetPosition();

        double minDistance = 1e9;

        int nearestUAV = -1;

        for (int j = 0; j < 3; j++)
        {
            Vector uavPosition =
                uavMobility[j]->GetPosition();

            double dx = userPosition.x - uavPosition.x;
            double dy = userPosition.y - uavPosition.y;
            double dz = userPosition.z - uavPosition.z;

            double distance =
                std::sqrt(dx * dx + dy * dy + dz * dz);

            if (distance < minDistance)
            {
                minDistance = distance;
                nearestUAV = j;
            }
        }

        uavUserCount[nearestUAV]++;

        userAssociatedUAV[i] = nearestUAV;

        std::cout << "User " << i
                  << " associated with UAV "
                  << nearestUAV
                  << " | Distance: "
                  << minDistance << " meters\n";
    }

    // --------------------------------------------------
    // STEP 11: DISPLAY UAV LOAD
    // --------------------------------------------------

    std::cout << "\nUAV User Load:\n";

    for (int j = 0; j < 3; j++)
    {
        std::cout << "UAV " << j
                  << " serves "
                  << uavUserCount[j]
                  << " users\n";
    }

    // --------------------------------------------------
    // STEP 12: BANDWIDTH ALLOCATION
    // --------------------------------------------------

    double totalBandwidth = 20.0;

    std::cout << "\nBandwidth Allocation:\n";

    for (int j = 0; j < 3; j++)
    {
        if (uavUserCount[j] > 0)
        {
            double bandwidthPerUser =
                totalBandwidth / uavUserCount[j];

            std::cout << "\nUAV " << j
                      << " Total Bandwidth: "
                      << totalBandwidth << " MHz\n";

            std::cout << "Connected Users: "
                      << uavUserCount[j] << "\n";

            std::cout << "Bandwidth per User: "
                      << bandwidthPerUser << " MHz\n";

            for (int i = 0; i < 30; i++)
            {
                if (userAssociatedUAV[i] == j)
                {
                    std::cout << "User " << i
                              << " receives "
                              << bandwidthPerUser
                              << " MHz\n";
                }
            }
        }
        else
        {
            std::cout << "\nUAV " << j
                      << " has no connected users.\n";
        }
    }

    // --------------------------------------------------
    // STEP 13: RUN AND STOP SIMULATION
    // --------------------------------------------------

    Simulator::Stop(Seconds(1));

    Simulator::Run();

    Simulator::Destroy();

    std::cout << "\nSimulation Completed Successfully!\n";

    return 0;
}
