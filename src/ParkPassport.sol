// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {ERC721} from "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";

contract ParkPassport is ERC721, Ownable {
    struct Park {
        string name;
        int32 latE6;
        int32 lonE6;
        bool exists;
    }

    mapping(uint256 => Park) public parks;
    mapping(address => mapping(uint256 => bool)) public stamped;
    mapping(uint256 => uint256) public tokenPark;
    uint256 public nextTokenId;

    event ParkAdded(uint256 indexed parkId, string name, int32 latE6, int32 lonE6);
    event Stamped(address indexed visitor, uint256 indexed parkId, uint256 tokenId);

    constructor() ERC721("Texas Park Passport", "TXPARK") Ownable(msg.sender) {}

    function addPark(uint256 parkId, string calldata name, int32 latE6, int32 lonE6) external onlyOwner {
        require(!parks[parkId].exists, "park exists");
        parks[parkId] = Park(name, latE6, lonE6, true);
        emit ParkAdded(parkId, name, latE6, lonE6);
    }

    function stamp(uint256 parkId) external returns (uint256 tokenId) {
        require(parks[parkId].exists, "unknown park");
        require(!stamped[msg.sender][parkId], "already stamped");
        stamped[msg.sender][parkId] = true;
        tokenId = nextTokenId++;
        tokenPark[tokenId] = parkId;
        emit Stamped(msg.sender, parkId, tokenId);
        _safeMint(msg.sender, tokenId);
    }
}
