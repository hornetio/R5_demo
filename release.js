function canRelease(statuses) {
  return statuses.length > 0 &&
    statuses.every(status => status === "passed");
}
