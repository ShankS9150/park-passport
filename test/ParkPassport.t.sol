// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;
import {Test} from "forge-std/Test.sol";
import {ParkPassport} from "../src/ParkPassport.sol";

contract ParkPassportTest is Test {
    ParkPassport p;
    address visitor = makeAddr("visitor");

    function setUp() public {
        p = new ParkPassport();
        p.addPark(1, "Enchanted Rock", 30496300, -98819700);
    }

    function test_Stamp() public {
        vm.prank(visitor);
        p.stamp(1);
        assertEq(p.balanceOf(visitor), 1);
    }

    function test_RevertWhen_DoubleStamp() public {
        vm.startPrank(visitor);
        p.stamp(1);
        vm.expectRevert("already stamped");
        p.stamp(1);
        vm.stopPrank();
    }

    function test_RevertWhen_NonOwnerAddsPark() public {
        vm.prank(visitor);
        vm.expectRevert();
        p.addPark(2, "Fake Park", 0, 0);
    }
}
