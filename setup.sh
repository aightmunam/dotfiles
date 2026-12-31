#!/usr/bin/env bash

echo "Setting up..."

CWD="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Pass 1 as the third argument to copy instead of linking.
install() {
  local dest="$HOME/$2"
  [[ -e "$CWD/$1" ]] || return 1
  mkdir -p "$(dirname "$dest")" || return 1
  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ -e "$dest.backup" || -L "$dest.backup" ]]; then
      echo "Keeping $dest because $dest.backup already exists." >&2
      return 1
    fi
    mv "$dest" "$dest.backup" || return 1
  fi

  if ! [[ "$3" -eq 1 ]]; then
    ln -s "$CWD/$1" "$HOME/$2"
  else
    cp -Ra "$CWD/$1" "$HOME/$2"
  fi
}

# clone_if_empty <target_dir> <repo_url>
#
# Clones a Git repository into the specified target directory,
# but only if the directory does not exist or is empty.
#
# Arguments:
#   target_dir - The directory to clone the repository into.
#   repo_url   - The URL of the Git repository to clone.
#
clone_if_empty() {
  local target_dir="$1"
  local repo_url="$2"

  if [ ! -d "$target_dir" ] || [ -z "$(ls -A "$target_dir")" ]; then
    echo "Cloning into $target_dir..."
    git clone --depth=1 "$repo_url" "$target_dir"
  else
    echo "Directory '$target_dir' exists and is not empty. Skipping clone."
  fi
}

###############################################################################
# dotfiles
###############################################################################

declare -a files=(
  .bash_profile
  .bashrc
  .dircolors
  .editorconfig
  .gitconfig
  .zshrc
)

for file in "${files[@]}"; do
  if [[ -f "$CWD/$file" ]]; then
    install "$file" "$file"
  fi
done

###############################################################################
# vim, nvim, tmux
###############################################################################

install "nvim" ".config/nvim" 1
install "vim" ".vim" 1
install ".vimrc" ".vimrc" 1
install "tmux/.tmux.conf" ".tmux.conf" 1

###############################################################################
# wezterm
###############################################################################

install "wezterm" ".config/wezterm" 1

###############################################################################
# oh my zsh
###############################################################################

clone_if_empty "$HOME/.oh-my-zsh" "https://github.com/ohmyzsh/ohmyzsh.git"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/themes/powerlevel10k" "https://github.com/romkatv/powerlevel10k.git"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/zsh-autosuggestions" "https://github.com/zsh-users/zsh-autosuggestions"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/zsh-syntax-highlighting" "https://github.com/zsh-users/zsh-syntax-highlighting.git"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/fast-syntax-highlighting" "https://github.com/zdharma-continuum/fast-syntax-highlighting.git"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/k" "https://github.com/supercrabtree/k"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/zsh-autocomplete" "https://github.com/marlonrichert/zsh-autocomplete.git"
clone_if_empty "${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/autojump-setup" "https://github.com/wting/autojump.git"
cd ${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}/plugins/autojump-setup && python3 install.py
###############################################################################
# zinit
###############################################################################

clone_if_empty "$HOME/.zinit/bin" "https://github.com/zdharma-continuum/zinit.git"

echo "Restart Zsh to load the configuration."
