#!/bin/bash
npx hardhat node --port 7545
npx hardhat run scripts/deploy.js --network gana
