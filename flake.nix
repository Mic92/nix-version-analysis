{
  description = "Nix version analysis from Fastly CDN logs";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python313;
          pythonPackages = python.pkgs;
        in
        {
          default = pkgs.mkShell {
            buildInputs = with pkgs; [
              python
              pythonPackages.mypy
              pythonPackages.ruff
              pythonPackages.setuptools
              pythonPackages.build

              # Runtime dependencies
              awscli2
              zstd
            ];

            shellHook = ''
              echo "Nix version analysis development environment"
              echo "Python: ${python.version}"
              echo "Available commands:"
              echo "  ruff check .    - Run linting"
              echo "  ruff format .   - Format code"
              echo "  mypy .          - Run type checking"
            '';
          };
        });

      packages = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python313;
          pythonPackages = python.pkgs;
        in
        {
          default = pythonPackages.buildPythonPackage {
            pname = "nix-version-analysis";
            version = "0.1.0";
            src = ./.;
            format = "pyproject";

            nativeBuildInputs = with pythonPackages; [
              setuptools
            ];

            nativeCheckInputs = with pythonPackages; [
              mypy
              ruff
            ];

            checkPhase = ''
              runHook preCheck
              ruff check .
              mypy .
              runHook postCheck
            '';

            meta = with pkgs.lib; {
              description = "Analyze Nix and Lix version usage from Fastly CDN logs";
              license = licenses.mit;
              maintainers = [ ];
            };
          };
        });
    };
}
