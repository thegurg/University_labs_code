{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  name = "rust-env";

  packages = with pkgs; [
    rustc
    cargo
    rustfmt
    clippy
    rust-analyzer
    # Optional extras
    cargo-watch
    cargo-edit
    cargo-audit
  ];

  RUST_SRC_PATH = "${pkgs.rust.packages.stable.rustPlatform.rustLibSrc}";
}