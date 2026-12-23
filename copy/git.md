## Review a change

If two agents worked in the same checkout, inspect **Changed files** in each chat first. Then select **Git** in the sidebar to review the combined changes in your repository. Pick a changed file to inspect its diff. Stage the files you want to include, review the staged changes and enter a commit message. You can also ask an agent to draft the message.

## Switch branches

Press `Ctrl+Shift+B` on Linux and Windows or `⌘⇧B` on macOS to open the branch switcher. Search for a local or remote branch, or choose **New branch**.

![Local and remote branches](/media/git-branch-switcher.webp)

## Resolve merge conflicts

Click a conflicted file in the Git panel to open it at its first conflict. Above each one, choose **Accept Current**, **Accept Incoming** or **Accept Both**. **Resolve with Agent** proposes a solution that you accept or reject. Every choice is one undo step. When you save the file after the last conflict, CresoEdit stages it for you. [Read the details](https://github.com/cresohq/cresoedit/blob/main/docs/user/git-and-github.md#resolving-conflicts).

## Publish your work

Commit the staged changes, then publish the new branch or sync a branch that already tracks a remote. Use [Pull requests and Creso Pilot](/docs/pilot/) to review the result on GitHub.
