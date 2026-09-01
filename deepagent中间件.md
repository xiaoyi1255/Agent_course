| 中间件                     | 功能                               | 是否需要后端 |
| -------------------------- | ---------------------------------- | ------------ |
| `FilesystemMiddleware`     | 提供文件读写、查找、执行命令等工具 | ✅            |
| `HumanInTheLoopMiddleware` | 提供在调用工具前中断的能力         | ❌            |
| `SkillsMiddleware`         | 提供skills能力                     | ✅            |
| `MemoryMiddleware`         | 提供记忆能力                       | ✅            |
| `SummarizationMiddleware`  | 提供上下文压缩的能力               | ✅            |