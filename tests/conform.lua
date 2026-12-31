local save, finish, message, level
package.loaded['conform.util'] = { root_file = function() end }
package.loaded.conform = {
  setup = function(opts) save = opts.format_on_save end,
  format = function(_, callback) finish = callback end,
}
vim.notify = function(text, severity) message, level = text, severity end
dofile('nvim/lua/plugins/conform.lua').config()

vim.cmd.Format()
assert(not message, 'Premature notification: ' .. tostring(message))
finish('formatter failed')
assert(level == vim.log.levels.ERROR and message:find('formatter failed', 1, true))

vim.cmd.FormatToggle()
message = nil
local _, done = save(0)
assert(not message, 'Premature save notification: ' .. tostring(message))
done(nil)
assert(message and message:find('success', 1, true))
