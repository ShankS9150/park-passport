// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;
import {Script} from "forge-std/Script.sol";
import {ParkPassport} from "../src/ParkPassport.sol";

contract Deploy is Script {
    function run() external {
        vm.startBroadcast();
        ParkPassport p = new ParkPassport();
        p.addPark(1, "Enchanted Rock", 30496300, -98819700);
        p.addPark(2, "Palo Duro Canyon", 34947400, -101659500);
        p.addPark(3, "Big Bend Ranch", 29470000, -103957000);
        vm.stopBroadcast();
    }
}
