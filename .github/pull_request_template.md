# Pull Request

## Summary

Describe the change and why it is needed.

## GO-RAVLN Area

- [ ] Perception
- [ ] Mapping
- [ ] Frontier / WTRP
- [ ] Planning
- [ ] Control
- [ ] ROS 2 bridge
- [ ] Runtime
- [ ] Documentation
- [ ] Tests

## Robot Safety Checklist

- [ ] I considered whether this affects real robot motion.
- [ ] I did not bypass `dry_run`.
- [ ] I did not change velocity limits, or I clearly documented and justified the change.
- [ ] I did not bypass emergency stop behavior.
- [ ] Failure cases still convert to stop commands.

## Open Source Hygiene

- [ ] No model weights are included.
- [ ] No datasets are included.
- [ ] No tokens, secrets, or `.env` files are included.
- [ ] No logs or private robot data are included.
- [ ] No videos are included.
- [ ] No Xiaomi official CyberDog source code is copied.

## Tests and Docs

- [ ] I added or updated tests.
- [ ] I ran `pytest`.
- [ ] I updated documentation if behavior, APIs, topics, or safety limits changed.

## Additional Notes

Add validation notes, screenshots, or known limitations.

